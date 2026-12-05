# XCL Core node. Built by .github/workflows/release-builds.yml from the Linux
# release binaries.
#
#   docker run -d --name xcl -p 9888:9888 -v xcl-data:/data ghcr.io/projectxcel/projectxcl:latest
#   docker exec xcl projectxcl-cli -datadir=/data getblockchaininfo
FROM ubuntu:22.04
ARG BIN_DIR
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates && rm -rf /var/lib/apt/lists/* \
    && useradd -r -m -d /data xcl
COPY ${BIN_DIR}/bin/projectxcld ${BIN_DIR}/bin/projectxcl-cli ${BIN_DIR}/bin/projectxcl-tx /usr/local/bin/
USER xcl
VOLUME /data
EXPOSE 9888
ENTRYPOINT ["projectxcld", "-datadir=/data", "-printtoconsole"]
