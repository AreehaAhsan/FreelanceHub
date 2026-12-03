import os
import socket

from fastapi import APIRouter, Request
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import engine

router = APIRouter(tags=["System"])


@router.get("/health")
def health_check():
    # Get hostname
    hostname = socket.gethostname()

    # Read configured server IP from environment
    server_ip = os.getenv("SERVER_IP")

    # Check database connectivity
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        database_status = True

    except SQLAlchemyError:
        database_status = False

    return {
        "hostname": hostname,
        "ip": server_ip,
        "database_reachable": database_status
    }


@router.get("/whoami")
def who_am_i(request: Request):
    # Identify requesting client
    client_ip = request.client.host if request.client else "Unknown"

    # Read server IP from environment
    server_ip = os.getenv("SERVER_IP")

    # Determine whether connection is local or remote
    if client_ip in ("127.0.0.1", "::1", server_ip):
        connection_type = "LOCAL"
    else:
        connection_type = "REMOTE"

    return {
        "client_ip": client_ip,
        "server_ip": server_ip,
        "connection_type": connection_type
    }
