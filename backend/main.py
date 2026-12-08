import os
import secrets
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta
from typing import Annotated, Literal
from zoneinfo import ZoneInfo

import psycopg
from fastapi import Cookie, Depends, FastAPI, HTTPException, Path, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import core_client
from security import matches, password_hash, session_hash
from store import ROOT, active_bookings, connect, hold, initialize, read_bookings, take_slot_lock

SESSION = "campusbook_session"
OPENING = 9
CLOSING = 17
TIMEZONE = ZoneInfo("Asia/Karachi")
DUMMY_PASSWORD = password_hash("unused timing placeholder")
ACTIVE = {"confirmed", "pending"}


@asynccontextmanager
async def lifespan(_app):
    initialize()
    yield


app = FastAPI(title="CampusBook API", version="1.0.0", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, error: RequestValidationError):
    fields = [{"field": ".".join(map(str, item["loc"])), "message": item["msg"]}
              for item in error.errors()]
    return JSONResponse({"detail": "Check the values and try again.", "fields": fields}, 422)


@app.exception_handler(psycopg.Error)
@app.exception_handler(core_client.CoreUnavailable)
async def service_error(_request: Request, error: Exception):
    message = str(error) if isinstance(error, core_client.CoreUnavailable) else (
        "Storage is temporarily unavailable. Please retry.")
    return JSONResponse({"detail": message}, 503)


class Login(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


ResourceId = Annotated[int, Field(ge=1, le=6, strict=True)]
Quantity = Annotated[int, Field(ge=0, le=2, strict=True)]


class Booking(BaseModel):
    day: date
    hour: int = Field(ge=OPENING, lt=CLOSING, strict=True)
    resources: list[ResourceId] = Field(min_length=1, max_length=6)
    maximum: tuple[Quantity, Quantity, Quantity] | None = None
    waitlist: bool = True


class Review(BaseModel):
    action: Literal["approve", "reject"]


class Notice(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    body: str = Field(min_length=1, max_length=1000)


def campus_today():
    return datetime.now(TIMEZONE).date()


def slot_started(day, hour):
    now = datetime.now(TIMEZONE)
    return day < now.date() or (day == now.date() and hour <= now.hour)


def auth(campusbook_session: Annotated[str | None, Cookie()] = None):
    if not campusbook_session or len(campusbook_session) > 128:
        raise HTTPException(401, "Sign in to continue.")
    with connect() as db:
        user = db.execute(
            "SELECT u.id,u.username,u.role FROM sessions s JOIN users u ON u.id=s.user_id "
            "WHERE s.token_hash=%s AND s.expires_at>now()",
            (session_hash(campusbook_session),),
        ).fetchone()
    if not user:
        raise HTTPException(401, "Your session expired. Sign in again.")
    return user


def admin(user=Depends(auth)):
    if user["role"] != "admin":
        raise HTTPException(403, "Administrator access is required.")
    return user


@app.get("/api/health")
def health():
    with connect() as db:
        db.execute("SELECT 1")
    if core_client.send("PING") != "OK":
        raise core_client.CoreUnavailable("The booking engine is temporarily unavailable.")
    return {"status": "ok"}


@app.get("/api/me")
def me(user=Depends(auth)):
    return {**user, "today": campus_today(), "current_hour": datetime.now(TIMEZONE).hour}


@app.post("/api/login")
def login(body: Login, response: Response):
    with connect() as db:
        user = db.execute("SELECT id,username,role,password_hash FROM users WHERE username=%s",
                          (body.username.strip().lower(),)).fetchone()
        valid = matches(body.password, user["password_hash"] if user else DUMMY_PASSWORD)
        if not user or not valid:
            raise HTTPException(401, "Check your username and password.")
        db.execute("DELETE FROM sessions WHERE expires_at<=now()")
        token = secrets.token_urlsafe(32)
        db.execute(
            "INSERT INTO sessions (token_hash,user_id,expires_at) "
            "VALUES (%s,%s,now()+interval '8 hours')", (session_hash(token), user["id"]),
        )
    response.set_cookie(SESSION, token, max_age=28_800, httponly=True, samesite="strict",
                        secure=os.getenv("COOKIE_SECURE") == "1")
    return {"username": user["username"], "role": user["role"]}


@app.post("/api/logout")
def logout(response: Response, campusbook_session: Annotated[str | None, Cookie()] = None):
    if campusbook_session and len(campusbook_session) <= 128:
        with connect() as db:
            db.execute("DELETE FROM sessions WHERE token_hash=%s", (session_hash(campusbook_session),))
    response.delete_cookie(SESSION, secure=os.getenv("COOKIE_SECURE") == "1",
                           httponly=True, samesite="strict")
    return {"status": "signed out"}


@app.get("/api/calendar")
def calendar(day: date, _user=Depends(auth)):
    if not campus_today() <= day <= campus_today() + timedelta(days=90):
        raise HTTPException(422, "Choose a date within the next 90 days.")
    with connect() as db:
        resources = db.execute("SELECT * FROM resources ORDER BY id").fetchall()
        occupied = db.execute(
            "SELECT hour,resource_id FROM slot_allocations WHERE day=%s ORDER BY hour,resource_id",
            (day,),
        ).fetchall()
    return {"day": day, "resources": resources, "occupied": occupied,
            "hours": list(range(OPENING, CLOSING)),
            "available_hours": [hour for hour in range(OPENING, CLOSING)
                                if not slot_started(day, hour)]}


@app.get("/api/bookings")
def bookings(user=Depends(auth)):
    with connect() as db:
        return read_bookings(db, "b.user_id=%s", (user["id"],))


@app.post("/api/bookings", status_code=201)
def book(body: Booking, user=Depends(auth)):
    if slot_started(body.day, body.hour) or body.day > campus_today() + timedelta(days=90):
        raise HTTPException(422, "Choose a future slot within the next 90 days.")
    resources = sorted(set(body.resources))
    if len(resources) != len(body.resources):
        raise HTTPException(422, "Select each resource only once.")
    allocated = [0, 0, 0]
    for identifier in resources:
        allocated[(identifier - 1) // 2] += 1
    maximum = list(body.maximum) if body.maximum is not None else allocated
    if any(claim < used for claim, used in zip(maximum, allocated)):
        raise HTTPException(422, "Maximum claims must cover the selected resources.")

    with connect() as db:
        take_slot_lock(db, body.day, body.hour)
        if slot_started(body.day, body.hour):
            raise HTTPException(422, "This slot has already started.")
        # Disallow retry duplicates for the same student and exact bundle.
        previous = read_bookings(
            db, "b.day=%s AND b.hour=%s AND b.user_id=%s "
            "AND b.state IN ('confirmed','pending','waitlisted')",
            (body.day, body.hour, user["id"]),
        )
        if any(row["resource_ids"] == resources for row in previous):
            raise HTTPException(409, "You already requested these resources for this slot.")

        result = core_client.check(resources, maximum, active_bookings(db, body.day, body.hour))
        if result != "GRANTED" and not body.waitlist:
            reason = ("At least one resource is already booked." if result == "BUSY" else
                      "The requested maximum could create an unsafe allocation.")
            raise HTTPException(409, reason)

        needs_approval = db.execute(
            "SELECT coalesce(bool_or(requires_approval),false) AS needed FROM resources "
            "WHERE id=ANY(%s)", (resources,),
        ).fetchone()["needed"]
        entry = db.execute(
            "INSERT INTO bookings (user_id,day,hour,state,maximum,needs_approval) "
            "VALUES (%s,%s,%s,'waitlisted',%s,%s) RETURNING id",
            (user["id"], body.day, body.hour, maximum, needs_approval),
        ).fetchone()
        for resource in resources:
            db.execute("INSERT INTO booking_items VALUES (%s,%s)", (entry["id"], resource))
        if result == "GRANTED":
            hold(db, {**entry, "day": body.day, "hour": body.hour, "resource_ids": resources},
                 "pending" if needs_approval else "confirmed")
        return read_bookings(db, "b.id=%s", (entry["id"],))[0]


def promote_waitlist(db, day, hour):
    if slot_started(day, hour):
        return
    waiting = read_bookings(db, "b.day=%s AND b.hour=%s AND b.state='waitlisted'", (day, hour))
    current = active_bookings(db, day, hour)
    for entry in reversed(waiting):
        if core_client.check(entry["resource_ids"], entry["maximum"], current) == "GRANTED":
            hold(db, entry, "pending" if entry["needs_approval"] else "confirmed")
            current.append(entry)


def transition(booking_id, user, action):
    with connect() as db:
        slot = db.execute("SELECT day,hour FROM bookings WHERE id=%s", (booking_id,)).fetchone()
        if not slot:
            raise HTTPException(404, "Booking not found.")
        take_slot_lock(db, slot["day"], slot["hour"])
        booking = db.execute("SELECT * FROM bookings WHERE id=%s", (booking_id,)).fetchone()
        if action == "cancel" and booking["user_id"] != user["id"]:
            raise HTTPException(404, "Booking not found.")
        if action == "cancel" and booking["state"] not in ACTIVE | {"waitlisted"}:
            raise HTTPException(409, "This booking is already closed.")
        if action != "cancel" and booking["state"] != "pending":
            raise HTTPException(409, "Only pending requests can be reviewed.")
        if action == "approve" and slot_started(slot["day"], slot["hour"]):
            raise HTTPException(409, "This slot has already started.")
        state = {"cancel": "cancelled", "approve": "confirmed", "reject": "rejected"}[action]
        db.execute("UPDATE bookings SET state=%s WHERE id=%s", (state, booking_id))
        if action != "approve" and booking["state"] in ACTIVE:
            db.execute("DELETE FROM slot_allocations WHERE booking_id=%s", (booking_id,))
            promote_waitlist(db, slot["day"], slot["hour"])
        return read_bookings(db, "b.id=%s", (booking_id,))[0]


@app.post("/api/bookings/{booking_id}/cancel")
def cancel(booking_id: Annotated[int, Path(gt=0)], user=Depends(auth)):
    return transition(booking_id, user, "cancel")


@app.get("/api/admin/requests")
def requests(_user=Depends(admin)):
    with connect() as db:
        return read_bookings(db, "b.needs_approval AND b.state IN ('pending','confirmed','rejected')",
                             ())


@app.post("/api/admin/requests/{booking_id}")
def review(booking_id: Annotated[int, Path(gt=0)], body: Review, user=Depends(admin)):
    return transition(booking_id, user, body.action)


@app.get("/api/notices")
def notices(limit: Annotated[int, Query(ge=1, le=100)] = 30, _user=Depends(auth)):
    with connect() as db:
        return db.execute(
            "SELECT n.id,n.title,n.body,n.created_at,coalesce(u.username,'CampusBook') AS author "
            "FROM notices n LEFT JOIN users u ON u.id=n.author_id ORDER BY n.id DESC LIMIT %s", (limit,),
        ).fetchall()


@app.post("/api/notices", status_code=201)
def publish_notice(body: Notice, user=Depends(auth)):
    title, content = body.title.strip(), body.body.strip()
    if not title or not content:
        raise HTTPException(422, "Both title and message are required.")
    with connect() as db:
        item = db.execute(
            "INSERT INTO notices (title,body,author_id) VALUES (%s,%s,%s) "
            "ON CONFLICT (title) DO NOTHING RETURNING id",
            (title, content, user["id"]),
        ).fetchone()
        if not item:
            raise HTTPException(409, "A notice with that title already exists.")
        return item


app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="frontend")
