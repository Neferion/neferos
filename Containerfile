# La base cambia a seconda della GPU: vedi neferos.env e .github/workflows/build.yml
ARG BASE_IMAGE=ghcr.io/ublue-os/bazzite-nvidia-open:stable

# Script e file di configurazione, montati durante la build ma non copiati cosi' come sono
FROM scratch AS ctx
COPY build_files /
COPY system_files /system_files
COPY guida /guida
COPY icone/foto /icone

# I disegni della schermata di avvio pesano 188 MB e si rifanno in mezzo minuto: nel progetto c'e' solo il programma che li fa.
# Si compila sulla stessa base, che e' gia' scaricata e ha quasi sempre il compilatore. Di qui passa avanti solo /tema.
FROM ${BASE_IMAGE} AS avvio
COPY sfondi /sfondi
RUN command -v gcc || dnf5 install -y gcc
RUN mkdir /tema && gcc -O3 -ffast-math -fopenmp -o /tmp/avvio /sfondi/avvio.c -lm && \
    /tmp/avvio /tema /sfondi/avvio/neferos.script.in && \
    cp -R /sfondi/avvio/neferos.plymouth /sfondi/avvio/1080 /sfondi/avvio/1440 /sfondi/avvio/2160 /tema/

FROM ${BASE_IMAGE}

# "bash /ctx/build.sh" e non "/ctx/build.sh": se i file passano da Windows il bit
# di esecuzione si perde, e cosi' non importa.
RUN --mount=type=bind,from=ctx,source=/,target=/ctx \
    --mount=type=bind,from=avvio,source=/tema,target=/tema-avvio \
    --mount=type=bind,from=avvio,source=/,target=/base \
    --mount=type=cache,dst=/var/cache \
    --mount=type=cache,dst=/var/log \
    --mount=type=tmpfs,dst=/tmp \
    bash /ctx/build.sh

# Una modifica si puo' perdere mentre podman mette via l'immagine: vedi date.py. Qui si guarda quella gia' messa via
RUN grep -qx 'performance=throughput-performance-neferos' /etc/tuned/ppd.conf && \
    grep -q 'set-hostname neferos$' /usr/libexec/bazzite-hardware-setup && \
    bootc container lint
