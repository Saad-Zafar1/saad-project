FROM ubuntu:24.04 AS build
RUN apt-get update && apt-get install -y --no-install-recommends g++ make \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /src
COPY . .
RUN make

FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends libstdc++6 \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 campusbook && useradd --uid 10001 --gid 10001 campusbook \
    && mkdir -p /run/campusbook /var/log/campusbook \
    && chown 10001:10001 /run/campusbook /var/log/campusbook
COPY --from=build /src/campusbook /usr/local/bin/campusbook
USER 10001:10001
CMD ["campusbook", "--serve", "/run/campusbook/booking.sock", "/var/log/campusbook/actions.log"]
