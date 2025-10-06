from typing import List
from fastapi import FastAPI, HTTPException
from database import database
from models import Cliente, ClienteIn
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

origins = [
    "http://localhost", 
    "http://localhost:5173"
]

app.add_middleware(
CORSMiddleware, 
allow_origins = origins, 
allow_methods = ["*"],
allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    await database.connect()


@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()


@app.get("/")
async def root():
    return {"message": "Bienvenidos a mi API REST"}


# GET
@app.get("/clientes", response_model=List[Cliente])
async def read_clientes():
    query = "SELECT * FROM clientes"
    rows = await database.fetch_all(query=query)
    return rows

# GET POR ID
@app.get("/clientes/{id}", response_model=Cliente)
async def read_cliente(id: int):
    query = "SELECT * FROM clientes WHERE id = :id"
    row = await database.fetch_one(query=query, values={"id": id})
    if not row:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return row

# POST
@app.post("/clientes", response_model=Cliente)
async def create_cliente(cliente: ClienteIn):
    query = """
        INSERT INTO clientes (dni, nombre, apellido, direccion, telefono)
        VALUES (:dni, :nombre, :apellido, :direccion, :telefono)
    """
    last_record_id = await database.execute(query=query, values=cliente.dict())
    return {**cliente.dict(), "id": last_record_id}


# PUT
@app.put("/clientes/{id}", response_model=Cliente)
async def update_cliente(id: int, cliente: ClienteIn):
    # Verificar si existe
    existe = await database.fetch_one("SELECT * FROM clientes WHERE id = :id", {"id": id})
    if not existe:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")

    query = """
        UPDATE clientes
        SET dni = :dni, nombre = :nombre, apellido = :apellido,
            direccion = :direccion, telefono = :telefono
        WHERE id = :id
    """
    values = {**cliente.dict(), "id": id}
    await database.execute(query=query, values=values)

    return {**cliente.dict(), "id": id}


# DELETE
@app.delete("/clientes/{id}")
async def delete_cliente(id: int):
    # Verificar si existe
    existe = await database.fetch_one("SELECT * FROM clientes WHERE id = :id", {"id": id})
    if not existe:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")

    query = "DELETE FROM clientes WHERE id = :id"
    await database.execute(query=query, values={"id": id})

    return {"success": True, "mensaje": f"Cliente con id {id} eliminado correctamente"}