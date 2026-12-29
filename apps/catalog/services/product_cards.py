from cart.repositories import ListCartLinesRepository


def card_context(request, products):
    lines = ListCartLinesRepository(request.user.pk) if request.user.is_authenticated else []
    amounts = {line.product_id: line.quantity for line in lines}
    for product in products:
        product.cart_quantity = amounts.get(product.pk)
    return {"products": products, "cart_count": len(lines), "quick_add": True}
