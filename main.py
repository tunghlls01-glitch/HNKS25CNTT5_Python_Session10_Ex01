'''
lỗi Thiếu db.commit() sau db.add() dẫn đến dữ liệu nằm trong session không được ghi xuống 
mysql, khắc phục  gọi db.commit() và db.refresh(new_product) sau db.add(new_product).
Lỗi không đóng Session, không được giải phóng dẫn đến có thể cạn, giải pháp đặt db.close() trong khối finally hoặc sử dụng Dependency get_db()
'''
from fastapi import FastAPI, status
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://root:123456@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)

Base.metadata.create_all(bind=engine)

class ProductCreate(BaseModel):
    sku: str
    name: str
    price: float

app = FastAPI()

@app.post("/products")
def create_product(product: ProductCreate):
    db = SessionLocal() # Mở kết nối MySQL
    try:
        new_product = ProductModel(
            sku=product.sku,
            name=product.name,
            price=product.price
        )
        db.add(new_product) # Thêm vào session
        db.commit()
        db.refresh(new_product)
        return {
            "message": "Product prepared successfully", 
            "data": {"sku": product.sku, "name": product.name}
        }
    finally:
        db.close()
