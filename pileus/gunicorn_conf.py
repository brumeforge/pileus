"""How Gunicorn serves the portal. It reads the names below."""

from pileus import mails
from pileus.logs import LOGGING
from pileus.server import PORT

bind = f"0.0.0.0:{PORT}"
# Threads share the memory of one process: each process costs about 70 MB.
workers = 1
threads = 8
# Traefik sends here the cookies of the applications, and some have many.
limit_request_field_size = 32 * 1024
# Otherwise a header could change the path of a request that comes from the machine itself.
forwarder_headers = ""
# The only place to write in a read-only container, apart from the data.
worker_tmp_dir = "/dev/shm"  # noqa: S108
control_socket_disable = True
logconfig_dict = LOGGING


def worker_exit(server: object, worker: object) -> None:
    mails.finish()
