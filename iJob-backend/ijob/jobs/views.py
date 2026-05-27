from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from .models import Category, Job
from .serializers import CategorySerializer, JobSerializer
import math

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        # Match Flutter expecting 'results' key or JSON list depending on data type
        return Response({"results": serializer.data})

class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def nearby(self, request):
        lat = request.query_params.get('lat')
        lng = request.query_params.get('lng')
        radius = request.query_params.get('radius', 10) # default 10km

        if not lat or not lng:
            return Response({"error": "lat and lng are required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            lat = float(lat)
            lng = float(lng)
            radius = float(radius)
        except ValueError:
            return Response({"error": "invalid coordinates"}, status=status.HTTP_400_BAD_REQUEST)

        # Simple bounding box / distance filter
        # 1 degree of latitude is ~111 km
        # 1 degree of longitude is ~111 * cos(latitude) km
        deg_lat = radius / 111.0
        deg_lng = radius / (111.0 * math.cos(math.radians(lat))) if math.cos(math.radians(lat)) != 0 else 0

        # Note: For production, PostGIS is better. For this assignment, 
        # a simple latitude/longitude bounding box filter will do.
        jobs = Job.objects.filter(
            latitude__gte=lat - deg_lat,
            latitude__lte=lat + deg_lat,
            longitude__gte=lng - deg_lng,
            longitude__lte=lng + deg_lng,
        )

        serializer = self.get_serializer(jobs, many=True)
        return Response({"results": serializer.data})

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        # Flutter's dio.post returns just the JSON object: `return JobModel.fromJson(response.data);`
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
