FROM scratch
ARG TARGETPLATFORM
COPY $TARGETPLATFORM/latticequest /latticequest
USER 65532:65532
ENTRYPOINT ["/latticequest"]
