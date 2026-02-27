// LOAD PRODUCTS ON HOMEPAGE
async function loadProducts(){

    let res = await fetch('/products')
    let products = await res.json()

    let html = ""

    products.forEach(p => {

        html += `
        <div class="card">

            <img src="/static/images/${p.image}">

            <h3>${p.name}</h3>

            <p>${p.description}</p>

            <h4>₹${p.price}</h4>

            <button onclick="addCart(${p.id})">
                Add to Cart
            </button>

            <button class="buy" onclick="buyNow(${p.id})">
                Buy Now
            </button>

        </div>
        `
    })

    let container = document.getElementById("products")

    if(container){
        container.innerHTML = html
    }
}


// ADD TO CART
async function addCart(id){

    await fetch('/cart', {
        method:'POST',
        headers:{
            'Content-Type':'application/json'
        },
        body: JSON.stringify({
            product_id: id,
            quantity: 1
        })
    })

    alert("Added to cart")
}


// BUY NOW
async function buyNow(id){

    await fetch('/cart', {
        method:'POST',
        headers:{
            'Content-Type':'application/json'
        },
        body: JSON.stringify({
            product_id: id,
            quantity: 1
        })
    })

    await fetch('/checkout', {
        method:'POST'
    })

    alert("Order placed successfully")
}


// LOAD CART ITEMS
async function loadCart(){

    let res = await fetch('/cart')
    let items = await res.json()

    let html = ""
    let total = 0

    items.forEach(item => {

        total += item.price * item.quantity

        html += `
        <div class="card">

            <img src="/static/images/${item.image}">

            <h3>${item.name}</h3>

            <p>Price: ₹${item.price}</p>

            <p>
                <button onclick="decrease(${item.id})">-</button>

                ${item.quantity}

                <button onclick="increase(${item.id})">+</button>
            </p>

            <button onclick="removeItem(${item.id})">
                Remove
            </button>

        </div>
        `
    })

    html += `<h2>Total: ₹${total}</h2>`

    let container = document.getElementById("cart-items")

    if(container){
        container.innerHTML = html
    }
}


// INCREASE QUANTITY
async function increase(id){

    await fetch(`/cart/increase/${id}`, {
        method:'PUT'
    })

    loadCart()
}


// DECREASE QUANTITY
async function decrease(id){

    await fetch(`/cart/decrease/${id}`, {
        method:'PUT'
    })

    loadCart()
}


// REMOVE ITEM
async function removeItem(id){

    await fetch(`/cart/${id}`, {
        method:'DELETE'
    })

    loadCart()
}


// LOAD PRODUCTS AUTOMATICALLY IF HOMEPAGE
if(document.getElementById("products")){
    loadProducts()
}


// LOAD CART AUTOMATICALLY IF CART PAGE
if(document.getElementById("cart-items")){
    loadCart()
}