
import os
import requests


_raw_url = os.getenv(
    "TRUSTDESK_API_URL",
    "http://127.0.0.1:8000/api"
).rstrip("/")
BASE_URL = _raw_url if _raw_url.endswith("/api") else f"{_raw_url}/api"


def get_tickets(
    status=None,
    search=None
):

    params = {}

    if status:
        params["status"] = status

    if search:
        params["search"] = search

    response = requests.get(
        f"{BASE_URL}/tickets",
        params=params,
        timeout=15
    )

    response.raise_for_status()

    return response.json()


def get_ticket(ticket_id):

    response = requests.get(
        f"{BASE_URL}/tickets/{ticket_id}",
        timeout=15
    )

    response.raise_for_status()

    return response.json()


def get_ticket_stats():

    response = requests.get(
        f"{BASE_URL}/tickets/stats",
        timeout=15
    )

    response.raise_for_status()

    return response.json()


def update_ticket_status(ticket_id, status):

    response = requests.patch(
        f"{BASE_URL}/tickets/{ticket_id}/status",
        json={"status": status},
        timeout=15
    )

    response.raise_for_status()

    return response.json()


def run_triage(ticket_id):

    response = requests.post(
        f"{BASE_URL}/triage/{ticket_id}",
        timeout=90
    )

    response.raise_for_status()

    return response.json()


def get_triage(ticket_id):

    response = requests.get(
        f"{BASE_URL}/triage/{ticket_id}",
        timeout=15
    )

    if response.status_code == 404:
        return None

    response.raise_for_status()

    return response.json()


def generate_rag_draft(ticket_id):

    response = requests.post(
        f"{BASE_URL}/rag/{ticket_id}",
        timeout=120
    )

    response.raise_for_status()

    return response.json()


def get_rag_draft(ticket_id):

    response = requests.get(
        f"{BASE_URL}/rag/{ticket_id}",
        timeout=15
    )

    if response.status_code == 404:
        return None

    response.raise_for_status()

    return response.json()


def run_evaluation():

    response = requests.post(
        f"{BASE_URL}/evaluations/run",
        timeout=120
    )

    response.raise_for_status()

    return response.json()


def get_latest_evaluation():

    response = requests.get(
        f"{BASE_URL}/evaluations/latest",
        timeout=30
    )

    if response.status_code == 404:
        return None

    response.raise_for_status()

    return response.json()


def get_evaluation_history():

    response = requests.get(
        f"{BASE_URL}/evaluations/history",
        timeout=30
    )

    response.raise_for_status()

    return response.json()
