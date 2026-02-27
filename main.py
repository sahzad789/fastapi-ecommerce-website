from fastapi import FastAPI, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
import models, schemas, auth
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import shutil
from fastapi import File, UploadFile
import os

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Register
@app.post("/register")
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    hashed = auth.hash_password(user.password)
    new_user = models.User(username=user.username, password=hashed)
    db.add(new_user)
    db.commit()
    return {"message": "User created"}


# Login
@app.post("/login")
def login(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if not db_user or not auth.verify_password(user.password, db_user.password):
        raise HTTPException(401, "Invalid credentials")

    token = auth.create_token({"user_id": db_user.id})
    return {"token": token}


# Add product (Admin)
@app.post("/products")
def add_product(
    name: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    # ensure folder exists
    folder = "static/images"
    os.makedirs(folder, exist_ok=True)

    # save image
    file_path = os.path.join(folder, image.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    # save to database
    product = models.Product(
        name=name,
        description=description,
        price=price,
        image=image.filename
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    return {"message": "Product saved successfully"}


# Get products
@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    return db.query(models.Product).all()


# Add to cart
@app.post("/cart")
def add_to_cart(cart: schemas.CartCreate, db: Session = Depends(get_db)):
    new_cart = models.Cart(user_id=1, product_id=cart.product_id, quantity=cart.quantity)
    db.add(new_cart)
    db.commit()
    return {"message": "Added to cart"}


# Checkout
@app.post("/checkout")
def checkout(db: Session = Depends(get_db)):
    db.query(models.Cart).delete()
    db.commit()
    return {"message": "Order placed"}


# Frontend pages
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/login-page", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.get("/register-page", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@app.get("/cart-page", response_class=HTMLResponse)
def cart_page(request: Request):
    return templates.TemplateResponse("cart.html", {"request": request})


@app.get("/admin-page", response_class=HTMLResponse)
def admin_page(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})



@app.get("/cart")
def get_cart(db: Session = Depends(get_db)):

    cart_items = db.query(models.Cart).all()

    result = []

    for item in cart_items:

        product = db.query(models.Product).filter(models.Product.id == item.product_id).first()

        result.append({
            "id": item.id,
            "name": product.name,
            "price": product.price,
            "image": product.image,
            "quantity": item.quantity
        })

    return result


@app.put("/cart/increase/{cart_id}")
def increase_quantity(cart_id: int, db: Session = Depends(get_db)):

    cart = db.query(models.Cart).filter(models.Cart.id == cart_id).first()

    cart.quantity += 1

    db.commit()

    return {"message": "Quantity increased"}


@app.put("/cart/decrease/{cart_id}")
def decrease_quantity(cart_id: int, db: Session = Depends(get_db)):

    cart = db.query(models.Cart).filter(models.Cart.id == cart_id).first()

    if cart.quantity > 1:
        cart.quantity -= 1
    else:
        db.delete(cart)

    db.commit()

    return {"message": "Quantity decreased"}


@app.delete("/cart/{cart_id}")
def delete_cart(cart_id: int, db: Session = Depends(get_db)):

    cart = db.query(models.Cart).filter(models.Cart.id == cart_id).first()

    db.delete(cart)

    db.commit()

    return {"message": "Item removed"}