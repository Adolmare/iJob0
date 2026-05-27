from rest_framework import serializers
from .models import Category, Job

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']

class JobSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())

    class Meta:
        model = Job
        fields = [
            'id', 'title', 'description', 'category', 'photos', 
            'offered_price', 'latitude', 'longitude', 'status', 'worker_id'
        ]
        read_only_fields = ['id', 'status', 'worker_id']

    def to_internal_value(self, data):
        # Map incoming 'lat' and 'lng' to 'latitude' and 'longitude' for ModelSerializer
        mutable_data = data.copy()
        if 'lat' in mutable_data:
            mutable_data['latitude'] = mutable_data.pop('lat')
        if 'lng' in mutable_data:
            mutable_data['longitude'] = mutable_data.pop('lng')
        
        # In dart Job.category is a String, we passed it using job.category. 
        # So mutable_data['category'] should just be the category ID string.
        # This fits nicely with PrimaryKeyRelatedField.

        # Ensure photos is at least an empty list if not provided, since the endpoint sends only few fields:
        # 'title', 'description', 'category', 'offered_price', 'lat', 'lng'
        if 'photos' not in mutable_data:
            mutable_data['photos'] = []

        return super().to_internal_value(mutable_data)
