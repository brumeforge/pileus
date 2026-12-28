# Pinned by digest: Dependabot then proposes every rebuild, security fixes included.
FROM ghcr.io/astral-sh/uv:0.14@sha256:63f073253f2826c7776cfd6072c08003422c4ada0ed87c7edc734ad2358f2c7f AS uv

FROM python:3.14-slim@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0 AS build
COPY --from=uv /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never UV_PROJECT_ENVIRONMENT=/opt/pileus
WORKDIR /src
# The dependencies change less often than the code: keep them in their own layer.
RUN apt-get update -qq && apt-get install -qq --no-install-recommends gettext >/dev/null
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY README.md LICENSE ./
COPY pileus pileus
RUN /opt/pileus/bin/django-admin compilemessages --verbosity=0
RUN uv sync --locked --no-dev --no-editable
# Django and allauth come with a hundred languages, a tenth of the image: only keep ours.
RUN find /opt/pileus/lib -path '*/locale/*' -prune -type d ! -name en ! -name __pycache__ \
    $(ls pileus/locale | sed 's/^/! -name /') -exec rm -r {} +
# The values are only there for the settings to load.
RUN PILEUS_URL=https://build.example.com PILEUS_SECRET_KEY=$(printf '%032d' 0) \
    PILEUS_SMTP_URL=smtp://localhost PILEUS_MAIL_FROM=build@example.com \
    /opt/pileus/bin/pileus collectstatic --no-input --verbosity=0 && rm -r data

FROM python:3.14-slim@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0
RUN useradd --uid 1000 --no-create-home --shell /usr/sbin/nologin pileus \
    && install -d -o pileus -g pileus -m 700 /data
COPY --from=build /opt/pileus /opt/pileus
ENV PATH=/opt/pileus/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PILEUS_DATA_DIR=/data
# Temporary files need a writable place: SQLite uses them to index or rebuild a large table.
ENV SQLITE_TMPDIR=/data TMPDIR=/data
USER pileus
VOLUME /data
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --start-interval=1s CMD ["pileus", "healthcheck"]
ENTRYPOINT ["pileus"]
CMD ["serve"]
