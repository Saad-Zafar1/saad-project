# Sprint 4 manual — Release and viva

**Goal:** Demonstrate the live HTTPS app, show measured concurrency results and defend the design.  
**Owner:** Solo student.  
**Release tag:** `v1.0`.

## Deploy on a student-controlled Linux host

Prepare a Linux host with Docker Engine and the Compose plugin, an HTTPS domain pointing at the host, and inbound HTTP/HTTPS allowed. Keep the database and Unix socket internal. Clone the course repository to the host.

1. In a private location on the host, prepare exported environment variables `DB_PASSWORD`, `STUDENT_PASSWORD`, and `ADMIN_PASSWORD`, each with a unique strong value. Student and admin passwords must have at least 12 characters. Set `COOKIE_SECURE=1`. Keep the secrets out of commands saved to the repository.
2. Run `docker compose up -d --build --wait`. By default the app binds to `127.0.0.1:8080`. If a local demo database already exists on this host, use a separate Compose project name and a different local app port to provision an independent database.
3. Install and enable Caddy on the host. Edit the Caddyfile for the host and reload Caddy. Replace the example hostname and adjust the proxy port if using an override.

```caddyfile
campusbook.example.org {
    reverse_proxy 127.0.0.1:8080
}
```

4. From another network, open the HTTPS URL, test the student demo account, check `/api/health`, and confirm browser reloads keep the secure cookie. Share demo credentials privately with the instructor.
5. Record the real live URL, screenshots and 60–90 second video in the repository README. Tag the tested revision `v1.0`.

## Measure the concurrent booking case

```sh
docker compose exec -T core campusbook --race unsafe
docker compose exec -T core campusbook --race safe
```

The commands run inside the deployed core container and each creates 500 request threads competing for 20 slots. The unsafe program deliberately separates the availability check and write. Capture both lines and fill the deployment record.

| Run | Requests | Slots | Granted | Busy | Duplicate grants | Elapsed ms |
|---|---:|---:|---:|---:|---:|---:|
| Unsafe, deployed host | 500 | 20 | [Measured] | [Measured] | [Measured] | [Measured] |
| Safe, deployed host | 500 | 20 | [Measured] | [Measured] | [Measured] | [Measured] |

**Host and date:** [Record actual environment]  
**Live URL:** [Actual HTTPS link]  
**Demo video:** [Actual recording link]

## Eight-minute final demonstration

| Time | Show |
|---|---|
| 0:00–0:45 | Campus booking problem and what a double booking costs |
| 0:45–2:30 | Sign in, browse tomorrow’s resources and request a bundle |
| 2:30–4:00 | Show waitlist promotion and review a pending booking |
| 4:00–5:30 | Trace request through Unix socket, C++ and PostgreSQL |
| 5:30–7:00 | Run the 500-thread comparison and read the measured counts |
| 7:00–8:00 | Show repo, CI, release tag, live URL and verification evidence |

Use the [short project report](../FINAL-REPORT.md) and [viva notes](VIVA.md). Complete the [retrospective](../retros/sprint-4.md) after the actual review.
