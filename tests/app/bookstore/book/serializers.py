from rest_framework import serializers

from .models import Author, Category, Book


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = '__all__'

    def validate(self, data):
        date_of_birth = data.get('date_of_birth')
        date_of_death = data.get('date_of_death')

        if date_of_birth and date_of_death and date_of_birth >= date_of_death:
            raise serializers.ValidationError({
                'date_of_death': 'Date of birth must be before date of death.'
            })
        return data


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'


class NestedBookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'

    author = AuthorSerializer(read_only=True)
    categories = CategorySerializer(many=True, read_only=True)
