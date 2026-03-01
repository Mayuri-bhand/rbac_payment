from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from django.shortcuts import get_object_or_404

from .models import User, Payment
from .serializers import RegisterSerializer, UserSerializer, PaymentSerializer
from .permissions import RolePermission


class RegisterView(generics.CreateAPIView):
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer


class ProfileView(generics.RetrieveAPIView):
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


class PaymentCreateView(generics.CreateAPIView):
    serializer_class = PaymentSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PaymentActionView(APIView):
    """Simulate initiating and confirming payments.

    - POST /api/payments/{id}/initiate/ -> set status to initiated and add reference
    - POST /api/payments/{id}/confirm/ -> set status to completed
    - POST /api/payments/{id}/fail/ -> set status to failed
    """
    permission_classes = (RolePermission,)
    allowed_roles = ['admin', 'manager']

    def post(self, request, pk, action):
        payment = get_object_or_404(Payment, pk=pk)
        if action == 'initiate':
            if payment.status != Payment.STATUS_PENDING:
                return Response({'detail': 'Cannot initiate'}, status=status.HTTP_400_BAD_REQUEST)
            payment.status = Payment.STATUS_INITIATED
            payment.reference = f"REF-{payment.id}-{payment.user.id}"
            payment.save()
            return Response(PaymentSerializer(payment).data)
        if action == 'confirm':
            if payment.status != Payment.STATUS_INITIATED:
                return Response({'detail': 'Cannot confirm'}, status=status.HTTP_400_BAD_REQUEST)
            payment.status = Payment.STATUS_COMPLETED
            payment.save()
            return Response(PaymentSerializer(payment).data)
        if action == 'fail':
            payment.status = Payment.STATUS_FAILED
            payment.save()
            return Response(PaymentSerializer(payment).data)
        return Response({'detail': 'Unknown action'}, status=status.HTTP_400_BAD_REQUEST)
