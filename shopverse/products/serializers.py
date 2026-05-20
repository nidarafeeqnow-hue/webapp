from rest_framework import serializers

from .models import Category, Product, Review


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug", "parent")


class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField()

    class Meta:
        model = Review
        fields = ("id", "user", "rating", "comment", "created_at")


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer()
    average_rating = serializers.FloatField(read_only=True)

    class Meta:
        model = Product
        fields = ("id", "name", "slug", "description", "price", "stock", "category", "average_rating")
