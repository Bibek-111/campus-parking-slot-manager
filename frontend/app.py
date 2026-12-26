from typing import Any

import requests
import streamlit as st


API_BASE_URL = "http://127.0.0.1:8000"
REQUEST_TIMEOUT_SECONDS = 8
FLASH_KEY = "parking_manager_success"

st.set_page_config(
    page_title="Campus Parking | Slot Manager",
    page_icon="🅿️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --campus-forest: #173d35;
        --campus-green: #2f765c;
        --campus-mint: #e8f2ed;
        --campus-ink: #18332c;
        --campus-muted: #61766e;
    }

    [data-testid="stAppViewContainer"] {
        background: linear-gradient(180deg, #f8fbf9 0%, #eef5f1 100%);
        color: var(--campus-ink);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #173d35 0%, #102d27 100%);
    }

    [data-testid="stSidebar"] * {
        color: #eef7f1;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        border-radius: 0.6rem;
        padding: 0.25rem 0.35rem;
    }

    [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.92);
        border: 1px solid #dce9e2;
        border-radius: 0.9rem;
        padding: 1rem 1.1rem;
        box-shadow: 0 0.2rem 0.8rem rgba(23, 61, 53, 0.05);
    }

    [data-testid="stMetricLabel"] {
        color: var(--campus-muted);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .campus-caption {
        color: var(--campus-muted);
        margin-top: -0.5rem;
        margin-bottom: 1.2rem;
    }

    .api-status {
        color: #c8ded3;
        font-size: 0.82rem;
        line-height: 1.4;
        overflow-wrap: anywhere;
    }

    div.stButton > button,
    div.stFormSubmitButton > button {
        border-radius: 0.6rem;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


class APIError(Exception):
    """An API request failed or returned data the frontend cannot use."""


def _format_api_detail(response: requests.Response) -> str:
    try:
        body = response.json()
    except ValueError:
        body = None

    if isinstance(body, dict):
        detail = body.get("detail")
        if isinstance(detail, list):
            messages = [
                f"{'.'.join(str(part) for part in item.get('loc', []))}: "
                f"{item.get('msg', 'Invalid value')}"
                for item in detail
                if isinstance(item, dict)
            ]
            if messages:
                return "; ".join(messages)
        if detail is not None:
            return str(detail)

    return response.text.strip() or response.reason or "The API request failed."


def _api_request(
    method: str,
    path: str,
    *,
    json: dict[str, Any] | None = None,
) -> Any:
    url = f"{API_BASE_URL}{path}"
    try:
        response = requests.request(
            method,
            url,
            json=json,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    except requests.Timeout as exc:
        raise APIError(
            f"The parking API at {API_BASE_URL} did not respond in time."
        ) from exc
    except requests.RequestException as exc:
        raise APIError(
            f"Could not connect to the parking API at {API_BASE_URL}. "
            "Make sure the FastAPI server is running."
        ) from exc

    if not response.ok:
        raise APIError(
            f"API error ({response.status_code}): {_format_api_detail(response)}"
        )
    if response.status_code == 204:
        return None

    try:
        return response.json()
    except ValueError as exc:
        raise APIError("The parking API returned an invalid response.") from exc


def _as_record(data: Any, description: str) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise APIError(f"The API returned an invalid {description}.")
    return data


def _fetch_slots() -> list[dict[str, Any]]:
    data = _api_request("GET", "/slots/")
    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise APIError("The API returned an invalid parking-slot list.")
    return data


def _fetch_zone_summary() -> list[dict[str, Any]]:
    data = _api_request("GET", "/stats/zone-summary")
    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise APIError("The API returned an invalid zone summary.")
    return data


def _flash_success(message: str) -> None:
    st.session_state[FLASH_KEY] = message
    st.rerun()


def _show_flash_message() -> None:
    message = st.session_state.pop(FLASH_KEY, None)
    if message:
        st.success(message)


def _page_heading(title: str, subtitle: str) -> None:
    st.title(title)
    st.markdown(f'<p class="campus-caption">{subtitle}</p>', unsafe_allow_html=True)


def _show_api_error(error: APIError) -> None:
    st.error(str(error))


def _dashboard() -> None:
    _page_heading(
        "📊 Parking Dashboard",
        "A live overview of campus parking capacity and activity.",
    )
    try:
        total_data = _as_record(
            _api_request("GET", "/stats/total-vehicles"),
            "vehicle statistics",
        )
        busiest_data = _as_record(
            _api_request("GET", "/stats/busiest-zone"),
            "busiest-zone statistics",
        )
        zones = _fetch_zone_summary()
    except APIError as exc:
        _show_api_error(exc)
        return

    occupied = sum(int(zone["occupied_slots"]) for zone in zones)
    free = sum(int(zone["free_slots"]) for zone in zones)
    busiest_zones = busiest_data["busiest_zones"]
    busiest_label = (
        ", ".join(str(zone) for zone in busiest_zones)
        if busiest_zones and busiest_data["occupied_count"]
        else "No occupied slots"
    )

    vehicle_col, occupied_col, free_col, busiest_col = st.columns(4)
    vehicle_col.metric("Registered vehicles", int(total_data["total_vehicles"]))
    occupied_col.metric("Occupied slots", occupied)
    free_col.metric("Free slots", free)
    busiest_col.metric(
        "Busiest zone",
        busiest_label,
        f"{int(busiest_data['occupied_count'])} occupied",
    )

    st.subheader("Zone occupancy")
    if zones:
        chart_data = {
            "Zone": [str(zone["slot_zone"]) for zone in zones],
            "Occupied": [int(zone["occupied_slots"]) for zone in zones],
            "Free": [int(zone["free_slots"]) for zone in zones],
        }
        st.bar_chart(
            chart_data,
            x="Zone",
            y=["Occupied", "Free"],
            stack="layered",
            height=330,
        )
    else:
        st.info("No parking zones are registered yet. Add a slot to get started.")

    if occupied + free:
        utilization = occupied / (occupied + free)
        st.caption(f"Campus occupancy: {utilization:.0%}")
        st.progress(utilization)


def _add_slot_page() -> None:
    _page_heading(
        "➕ Add Parking Slot",
        "Register an occupied or available slot in a campus zone.",
    )

    selected_status = st.selectbox(
        "Status",
        options=["Occupied", "Free"],
        key="add_slot_status",
    )
    if selected_status == "Free":
        st.caption("Free slots are saved without a vehicle number or owner.")

    with st.form("add_parking_slot_form", clear_on_submit=True):
        vehicle_number = st.text_input(
            "Vehicle Number",
            placeholder="e.g. KA-01-AB-1234",
            disabled=selected_status == "Free",
        )
        owner_name = st.text_input(
            "Owner Name",
            placeholder="Enter the registered owner's name",
            disabled=selected_status == "Free",
        )
        slot_zone = st.text_input(
            "Slot Zone",
            placeholder="e.g. North, A Block, Faculty",
        )
        submitted = st.form_submit_button(
            "Create parking slot",
            type="primary",
            width="stretch",
        )

    if submitted:
        payload = {
            "vehicle_number": vehicle_number if selected_status == "Occupied" else None,
            "owner_name": owner_name if selected_status == "Occupied" else None,
            "slot_zone": slot_zone,
            "status": selected_status,
        }
        try:
            created = _as_record(
                _api_request("POST", "/slots/", json=payload),
                "created slot",
            )
        except APIError as exc:
            _show_api_error(exc)
        else:
            _flash_success(f"Parking slot #{created['slot_id']} was added.")


def _view_slots_page() -> None:
    _page_heading(
        "🅿️ View Parking Slots",
        "Search and review current parking-space assignments.",
    )
    try:
        slots = _fetch_slots()
    except APIError as exc:
        _show_api_error(exc)
        return

    if not slots:
        st.info("No parking slots have been added yet.")
        return

    zone_options = ["All zones"] + sorted(
        {str(slot["slot_zone"]) for slot in slots}
    )
    filter_col, search_col = st.columns([1, 2])
    selected_zone = filter_col.selectbox("Filter by zone", zone_options)
    search = search_col.text_input(
        "Search vehicle or owner",
        placeholder="Type a vehicle number or owner name",
    ).strip().casefold()

    visible_slots = [
        slot
        for slot in slots
        if (selected_zone == "All zones" or slot["slot_zone"] == selected_zone)
        and (
            not search
            or search in str(slot.get("vehicle_number") or "").casefold()
            or search in str(slot.get("owner_name") or "").casefold()
        )
    ]

    st.caption(f"Showing {len(visible_slots)} of {len(slots)} slots")
    st.dataframe(
        [
            {
                "Slot ID": slot["slot_id"],
                "Vehicle Number": slot["vehicle_number"],
                "Owner Name": slot["owner_name"],
                "Zone": slot["slot_zone"],
                "Status": slot["status"],
            }
            for slot in visible_slots
        ],
        hide_index=True,
        width="stretch",
    )


def _update_slot_page() -> None:
    _page_heading(
        "✏️ Update Parking Slot",
        "Select a slot, edit its details, and save the changes.",
    )
    try:
        slots = _fetch_slots()
    except APIError as exc:
        _show_api_error(exc)
        return
    if not slots:
        st.info("There are no slots available to update.")
        return

    slot_by_id = {int(slot["slot_id"]): slot for slot in slots}
    selected_id = st.selectbox(
        "Select a slot",
        options=list(slot_by_id),
        format_func=lambda slot_id: (
            f"#{slot_id} · {slot_by_id[slot_id]['slot_zone']} · "
            f"{slot_by_id[slot_id]['status']}"
        ),
    )
    try:
        slot = _as_record(
            _api_request("GET", f"/slots/{selected_id}"),
            "parking slot",
        )
    except APIError as exc:
        _show_api_error(exc)
        return

    status_options = ["Occupied", "Free"]
    selected_status = st.selectbox(
        "Status",
        options=status_options,
        index=status_options.index(slot["status"]),
        key=f"update_status_{selected_id}",
    )
    if selected_status == "Free":
        st.caption("Saving as Free will clear the vehicle number and owner.")

    with st.form(f"update_slot_form_{selected_id}"):
        vehicle_number = st.text_input(
            "Vehicle Number",
            value=slot["vehicle_number"] or "",
            disabled=selected_status == "Free",
            key=f"update_vehicle_{selected_id}",
        )
        owner_name = st.text_input(
            "Owner Name",
            value=slot["owner_name"] or "",
            disabled=selected_status == "Free",
            key=f"update_owner_{selected_id}",
        )
        slot_zone = st.text_input(
            "Slot Zone",
            value=slot["slot_zone"],
            key=f"update_zone_{selected_id}",
        )
        submitted = st.form_submit_button(
            "Save changes",
            type="primary",
            width="stretch",
        )

    if submitted:
        payload = {
            "vehicle_number": vehicle_number if selected_status == "Occupied" else None,
            "owner_name": owner_name if selected_status == "Occupied" else None,
            "slot_zone": slot_zone,
            "status": selected_status,
        }
        try:
            _api_request("PUT", f"/slots/{selected_id}", json=payload)
        except APIError as exc:
            _show_api_error(exc)
        else:
            _flash_success(f"Parking slot #{selected_id} was updated.")


def _delete_slot_page() -> None:
    _page_heading(
        "🗑️ Delete Parking Slot",
        "Remove an existing slot after reviewing and confirming the selection.",
    )
    try:
        slots = _fetch_slots()
    except APIError as exc:
        _show_api_error(exc)
        return
    if not slots:
        st.info("There are no slots available to delete.")
        return

    slot_by_id = {int(slot["slot_id"]): slot for slot in slots}
    selected_id = st.selectbox(
        "Select a slot to delete",
        options=list(slot_by_id),
        format_func=lambda slot_id: (
            f"#{slot_id} · {slot_by_id[slot_id]['slot_zone']} · "
            f"{slot_by_id[slot_id]['status']}"
        ),
    )
    slot = slot_by_id[selected_id]
    st.warning(
        f"Selected slot #{selected_id}: {slot['status']} in zone "
        f"{slot['slot_zone']}."
    )
    with st.form(f"delete_slot_form_{selected_id}"):
        confirmed = st.checkbox(
            "I understand this action cannot be undone.",
            key=f"confirm_delete_{selected_id}",
        )
        submitted = st.form_submit_button(
            "Delete slot",
            type="primary",
            width="stretch",
        )

    if submitted:
        if not confirmed:
            st.error("Confirm the deletion before continuing.")
            return
        try:
            _api_request("DELETE", f"/slots/{selected_id}")
        except APIError as exc:
            _show_api_error(exc)
        else:
            _flash_success(f"Parking slot #{selected_id} was deleted.")


def _occupancy_summary_page() -> None:
    _page_heading(
        "📈 Occupancy Summary",
        "Compare occupied and available spaces across campus zones.",
    )
    try:
        zones = _fetch_zone_summary()
    except APIError as exc:
        _show_api_error(exc)
        return
    if not zones:
        st.info("No zone occupancy data is available yet.")
        return

    occupied = sum(int(zone["occupied_slots"]) for zone in zones)
    free = sum(int(zone["free_slots"]) for zone in zones)
    occupied_col, free_col, total_col = st.columns(3)
    occupied_col.metric("Occupied slots", occupied)
    free_col.metric("Free slots", free)
    total_col.metric("Total capacity", occupied + free)

    chart_data = {
        "Zone": [str(zone["slot_zone"]) for zone in zones],
        "Occupied": [int(zone["occupied_slots"]) for zone in zones],
        "Free": [int(zone["free_slots"]) for zone in zones],
    }
    st.bar_chart(
        chart_data,
        x="Zone",
        y=["Occupied", "Free"],
        stack="layered",
        height=360,
    )
    st.dataframe(
        [
            {
                "Zone": zone["slot_zone"],
                "Occupied Slots": zone["occupied_slots"],
                "Free Slots": zone["free_slots"],
                "Total Slots": (
                    int(zone["occupied_slots"]) + int(zone["free_slots"])
                ),
            }
            for zone in zones
        ],
        hide_index=True,
        width="stretch",
    )


PAGES = {
    "📊 Dashboard": _dashboard,
    "➕ Add Parking Slot": _add_slot_page,
    "🅿️ View Parking Slots": _view_slots_page,
    "✏️ Update Parking Slot": _update_slot_page,
    "🗑️ Delete Parking Slot": _delete_slot_page,
    "📈 Occupancy Summary": _occupancy_summary_page,
}


def main() -> None:
    with st.sidebar:
        st.markdown("## 🅿️ Campus Parking")
        st.caption("Slot Manager")
        selected_page = st.radio(
            "Navigation",
            options=list(PAGES),
            label_visibility="collapsed",
        )
        st.divider()
        st.markdown(
            f'<p class="api-status">API service<br>{API_BASE_URL}</p>',
            unsafe_allow_html=True,
        )

    _show_flash_message()
    PAGES[selected_page]()


main()