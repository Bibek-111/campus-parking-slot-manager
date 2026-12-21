from typing import Annotated, Literal, Optional

from pydantic import AfterValidator, BaseModel, ConfigDict, model_validator


SlotStatus = Literal["Occupied", "Free"]


def _trim_nonempty(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("Value cannot be empty")
    return value


def _normalize_vehicle_number(value: str) -> str:
    value = value.strip().upper()
    if not value:
        raise ValueError("Vehicle number cannot be empty")
    return value


NonEmptyText = Annotated[str, AfterValidator(_trim_nonempty)]
VehicleNumber = Annotated[str, AfterValidator(_normalize_vehicle_number)]


def _validate_slot_state(
    status: Optional[SlotStatus],
    vehicle_number: Optional[str],
    owner_name: Optional[str],
) -> None:
    if status == "Occupied":
        if vehicle_number is None or owner_name is None:
            raise ValueError(
                "Occupied slots require both vehicle_number and owner_name"
            )
    elif status == "Free":
        if vehicle_number is not None or owner_name is not None:
            raise ValueError(
                "Free slots require vehicle_number and owner_name to be null"
            )
    else:
        raise ValueError("A valid status is required")


class SlotCreate(BaseModel):
    vehicle_number: Optional[VehicleNumber] = None
    owner_name: Optional[NonEmptyText] = None
    slot_zone: NonEmptyText
    status: SlotStatus

    @model_validator(mode="after")
    def validate_slot_state(self) -> "SlotCreate":
        _validate_slot_state(self.status, self.vehicle_number, self.owner_name)
        return self


class SlotUpdate(BaseModel):
    vehicle_number: Optional[VehicleNumber] = None
    owner_name: Optional[NonEmptyText] = None
    slot_zone: Optional[NonEmptyText] = None
    status: Optional[SlotStatus] = None

    @model_validator(mode="after")
    def validate_partial_update(self) -> "SlotUpdate":
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        if "slot_zone" in self.model_fields_set and self.slot_zone is None:
            raise ValueError("slot_zone cannot be null")

        state_fields = {"status", "vehicle_number", "owner_name"}
        supplied_state_fields = self.model_fields_set & state_fields
        if supplied_state_fields and supplied_state_fields != state_fields:
            missing = ", ".join(sorted(state_fields - supplied_state_fields))
            raise ValueError(
                "status, vehicle_number, and owner_name must be updated together; "
                f"missing: {missing}"
            )
        if supplied_state_fields:
            _validate_slot_state(
                self.status,
                self.vehicle_number,
                self.owner_name,
            )
        return self


class SlotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slot_id: int
    vehicle_number: Optional[VehicleNumber]
    owner_name: Optional[NonEmptyText]
    slot_zone: NonEmptyText
    status: SlotStatus

    @model_validator(mode="after")
    def validate_slot_state(self) -> "SlotResponse":
        _validate_slot_state(self.status, self.vehicle_number, self.owner_name)
        return self