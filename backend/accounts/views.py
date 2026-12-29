from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from applications.demo import create_guest

from .serializers import RegisterSerializer, UserSerializer


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class DemoThrottle(AnonRateThrottle):
    rate = "10/hour"


class DemoView(APIView):
    """Log in to a fresh account with sample data, no sign-up needed."""

    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    throttle_classes = [DemoThrottle]

    def post(self, request):
        user = create_guest()
        if user is None:
            return Response(
                {"detail": "The demo is busy right now. Please try again later."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        refresh = RefreshToken.for_user(user)
        return Response(
            {"access": str(refresh.access_token), "refresh": str(refresh)},
            status=status.HTTP_201_CREATED,
        )


class MeView(generics.RetrieveAPIView):
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user
