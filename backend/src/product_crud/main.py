from product_crud.schema import Product
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI,HTTPException,Depends
import uvicorn
import product_crud.db_schema 
from product_crud.db import session,engine
from sqlalchemy.orm import Session
product_crud.db_schema.Base.metadata.create_all(bind=engine)

app=FastAPI()
products= [
    Product(id=1,name="phone",description="a smartphone", price=566.41,quantity=50),
    Product(id=2,name="watch",description="a smartphone", price=566.41,quantity=50),
    Product(id=3,name="helmet",description="a smartphone", price=566.41,quantity=50),
    Product(id=4,name="pencil",description="a smartphone", price=566.41,quantity=50),
    Product(id=5,name="bottle",description="a smartphone", price=566.41,quantity=50),
]
app.add_middleware(
    CORSMiddleware  ,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"]
)

def get_db():
    db=session()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db=session()
    count=db.query(product_crud.db_schema.Product).count()
    if count==0:
        for product in products:
            db.add(product_crud.db_schema.Product(**product.model_dump()))
        db.commit()
    db.close()
init_db()



@app.get("/products")
def get_products(db:Session=Depends(get_db)):
    db_products=db.query(product_crud.db_schema.Product).all()
    return db_products


@app.get("/products/{id}")
def get_one_product(id:int, db:Session=Depends(get_db)):
    db_product=db.query(product_crud.db_schema.Product).filter(product_crud.db_schema.Product.id==id).first()
    if db_product:
        return db_product    
    raise HTTPException(status_code=404,detail="Not found")


@app.post("/products")
def add_product(product:Product, db:Session=Depends(get_db)):
    
    db.add(product_crud.db_schema.Product(**product.model_dump()))
    db.commit()
    return "Added successfully"

@app.put("/products/{id}")
def update_product(id:int,product:Product,db:Session=Depends(get_db)):
    db_product=db.query(product_crud.db_schema.Product).filter(product_crud.db_schema.Product.id==id).first()
    if db_product:
        db_product.name=product.name
        db_product.description=product.description
        db_product.price=product.price
        db_product.quantity=product.quantity
        db.commit()
    else:
        raise HTTPException(status_code=404,detail="Not found")

@app.delete("/products/{id}")
def delete_product(id:int,db:Session=Depends(get_db)):
    db_product=db.query(product_crud.db_schema.Product).filter(product_crud.db_schema.Product.id==id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
        return "Deleted Successfully"
    raise HTTPException(status_code=404,detail="Not found")
# @app.get("/products")
# def get_products():
#     return products


# @app.get("/products/{id}")
# def get_one_product(id:int):
    
#     for product in products:
#         if product.id == id:
#             return product
#     raise HTTPException(status_code=404,detail="Not found")

# @app.post("/products")
# def add_product(product:Product):
#     products.append(product)
#     return product


# @app.put("/products")
# def update_product(id:int,product:Product):
#     for i in range (len(products)):
#         if products[i].id==id:
#             products[i]=product
#             return "updated successfully"
#     raise HTTPException(status_code=404,detail="Not found")

# @app.delete("/product")
# def delete_product(id:int):
#     for i in range(len(products)):
#         if products[i].id==id:
#              del products[i]
#              return "Deleted Successfully"
#     raise HTTPException(status_code=404,detail="Not found")

if __name__=="__main__":
    uvicorn.run("product_crud.main:app",host="0.0.0.0", port=8000, reload=True)