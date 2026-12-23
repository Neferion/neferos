# La base cambia a seconda della GPU: vedi neferos.env e .github/workflows/build.yml
ARG BASE_IMAGE=ghcr.io/ublue-os/bazzite-nvidia-open:stable

# Script e file di configurazione, montati durante la build ma non copiati cosi' come sono
FROM scratch AS ctx
COPY build_files /
COPY system_files /system_files

FROM ${BASE_IMAGE}

# "bash /ctx/build.sh" e non "/ctx/build.sh": se i file passano da Windows il bit
# di esecuzione si perde, e cosi' non importa.
RUN --mount=type=bind,from=ctx,source=/,target=/ctx \
    --mount=type=cache,dst=/var/cache \
    --mount=type=cache,dst=/var/log \
    --mount=type=tmpfs,dst=/tmp \
    bash /ctx/build.sh

RUN bootc container lint
