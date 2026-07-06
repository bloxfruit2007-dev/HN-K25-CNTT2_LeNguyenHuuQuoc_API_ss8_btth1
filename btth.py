from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI()
carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]
shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]


class Carriers(BaseModel):
    code: str
    name: str = Field(min_length=3)
    max_weight_capacity: int = Field(gt=0)
    status: str

class Shipments(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int = Field(gt=0)
    dispatch_date: str
    shift: str

@app.post("/carriers")
def create_carrier(carrier: Carriers):
    for item in carriers:
        if item["code"].lower() == carrier.code.lower():
            raise HTTPException(
                status_code=400,
                detail="Code already exists"
            )
    if carrier.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid status"
        )
    new_carrier = {
        "id": len(carriers) + 1,
        "code": carrier.code,
        "name": carrier.name,
        "max_weight_capacity": carrier.max_weight_capacity,
        "status": carrier.status
    }
    carriers.append(new_carrier)
    return {
        "message": "Create success",
        "data": new_carrier
    }

@app.get("/carriers")
def get_carriers(
    keyword: str = Query(default=None),
    status: str = Query(default=None),
    min_weight: int = Query(default=None)
):
    result = carriers
    if keyword:
        temp = []
        for item in result:
            if keyword.lower() in item["code"].lower() or keyword.lower() in item["name"].lower():
                temp.append(item)
        result = temp
    if status:
        temp = []
        for item in result:
            if item["status"] == status:
                temp.append(item)
        result = temp
    if min_weight:
        temp = []

        for item in result:
            if item["max_weight_capacity"] >= min_weight:
                temp.append(item)
        result = temp
    return result

@app.get("/carriers/{carrier_id}")
def get_carrier(carrier_id: int):

    for item in carriers:
        if item["id"] == carrier_id:
            return item

    raise HTTPException(
        status_code=404,
        detail="Carrier not found"
    )
@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, carrier: Carriers):
    if carrier.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid status"
        )
    for item in carriers:
        if item["id"] != carrier_id:
            if item["code"].lower() == carrier.code.lower():
                raise HTTPException(
                    status_code=400,
                    detail="Code already exists"
                )
    for item in carriers:
        if item["id"] == carrier_id:
            item["code"] = carrier.code
            item["name"] = carrier.name
            item["max_weight_capacity"] = carrier.max_weight_capacity
            item["status"] = carrier.status
            return {
                "message": "Update success",
                "data": item
            }
    raise HTTPException(
        status_code=404,
        detail="Carrier not found"
    )
@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id: int):
    for item in carriers:
        if item["id"] == carrier_id:
            carriers.remove(item)

            return {
                "message": "Delete success"
            }
    raise HTTPException(
        status_code=404,
        detail="Carrier not found"
    )
@app.post("/shipments")
def create_shipment(shipment: Shipments):
    carrier = None
    for item in carriers:
        if item["id"] == shipment.carrier_id:
            carrier = item
            break
    if carrier is None:
        raise HTTPException(
            status_code=404,
            detail="Carrier not found"
        )
    if carrier["status"] != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Carrier is not active"
        )
    if shipment.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(
            status_code=400,
            detail="Weight exceeds capacity"
        )
    new_shipment = {
        "id": len(shipments) + 1,
        "carrier_id": shipment.carrier_id,
        "order_reference": shipment.order_reference,
        "total_weight": shipment.total_weight,
        "dispatch_date": shipment.dispatch_date,
        "shift": shipment.shift
    }
    shipments.append(new_shipment)
    return {
        "message": "Create success",
        "data": new_shipment
    }
@app.get("/shipments")
def get_shipments():
    return shipments