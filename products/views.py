from django.db import transaction
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Product, Order, OrderItem, Payment
from .serializers import ProductSerializer, OrderSerializer
from django.http import HttpResponse
import uuid
from rest_framework.decorators import permission_classes
from rest_framework.permissions import IsAuthenticated
from .serializers import (
    ProductSerializer, OrderSerializer, UserRegistrationSerializer,
)

def home(requst):
    return HttpResponse("<h1>Welcome to Brewcart API</h1>")
# GET all products & POST new product
@api_view(['GET', 'POST'])
def product_list(request):
    # GET
    if request.method == 'GET':
        products = Product.objects.all()
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)    

    # POST
    elif request.method == 'POST':
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# GET single product, PUT update, DELETE
@api_view(['GET', 'PUT', 'DELETE'])
def product_detail(request, pk):
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    # GET
    if request.method == 'GET':
        serializer = ProductSerializer(product)
        return Response(serializer.data)

    # PUT (update)
    elif request.method == 'PUT':
        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # DELETE
    elif request.method == 'DELETE':
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_order(request):
    items = request.data.get("items", [])

    if not items:
        return Response(
            {"error": "Your cart is empty."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        with transaction.atomic():
            total_amount = 0
            order_items = []

            for item in items:
                product_id = item.get("product")
                quantity = int(item.get("quantity", 1))

                if quantity <= 0:
                    return Response(
                        {"error": "Quantity must be greater than zero."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                product = Product.objects.get(pk=product_id)

                order_items.append({
                    "product": product,
                    "quantity": quantity,
                    "price": product.price,
                })

                total_amount += product.price * quantity

            order = Order.objects.create(
                user=request.user,
                full_name=request.data.get("full_name"),
                email=request.data.get("email"),
                phone=request.data.get("phone"),
                address=request.data.get("address"),
                city=request.data.get("city"),
                pincode=request.data.get("pincode"),
                total_amount=total_amount,
                status="Pending Payment",
            )            

            for item in order_items:
                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    quantity=item["quantity"],
                    price=item["price"],
                )

        serializer = OrderSerializer(order)

        return Response(
            {
                "message": "Order created successfully!",
                "order": serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )

    except Product.DoesNotExist:
        return Response(
            {"error": "One or more products were not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    except (ValueError, TypeError):
        return Response(
            {"error": "Invalid product quantity or product ID."},
            status=status.HTTP_400_BAD_REQUEST,
        )              

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def simulate_payment(request, order_id):
    payment_method = request.data.get("payment_method")
    payment_result = request.data.get("result")

    try:
        order = Order.objects.get(pk=order_id, user=request.user)
    except Order.DoesNotExist:
        return Response(
            {"error": "Order not found."},
            status=status.HTTP_404_NOT_FOUND,
        )
    if order.status != "Pending Payment":
        return Response(
            {"error": "This order is not awaiting payment."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    valid_methods = ["UPI", "Card"]

    if payment_method not in valid_methods:
        return Response(
            {"error": "Select a valid payment method. UPI or Card"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if payment_result not in ["Success", "Failed"]:
        return Response(
            {"error": "Payment result must be Success or Failed."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    try:
        with transaction.atomic():
            transaction_id = f"DEMO-{uuid.uuid4().hex[:12].upper()}"

            payment = Payment.objects.create(
                order=order,
                amount=order.total_amount,
                payment_method=payment_method,
                status=payment_result,
                transaction_id=transaction_id,
            )
            if payment_result == "Success":
                order.status = "Confirmed"
                order.save(update_fields=["status"])

        return Response(
            {
                "message": (
                    "Payment Successful!"
                    if payment_result == "Success"
                    else "Payment failed. You can retry."
                ),
                "payment": {
                    "id": payment.id,
                    "order_id": order.id,
                    "amount": str(payment.amount),
                    "payment_method": payment.payment_method,
                    "status": payment.status,
                    "transaction_id": payment.transaction_id,
                },
                "order_status": order.status,
            },
            status=status.HTTP_201_CREATED,
        )
        
    except Exception:
        return Response(
            {"error": "Unable to process the simulated payment."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_orders(request):
    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related(
        "items__product"
    ).order_by("-created_at")

    serializer = OrderSerializer(orders, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(["POST"])
def register_user(request):
    serializer = UserRegistrationSerializer(data=request.data)

    if serializer.is_valid():
        user = serializer.save()

        return Response(
            {
                "message": "User registered successfully!",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                },
            },
            status=status.HTTP_201_CREATED,
        )
       
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )