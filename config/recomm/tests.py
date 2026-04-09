from django.test import TestCase, Client
from django.urls import reverse

# Create your tests here.


class DestinationListViewTests(TestCase):
    def setUp(self):
        # create one hotel and one restaurant to test ordering
        from .models import Hotel, Restaurant
        Hotel.objects.create(name="TestHotel", city="City", rating=4, price=100, category="Test", popularity=0.0)
        Restaurant.objects.create(name="TestResto", city="City", rating=4, price=20, food_type="Test")

    def test_restaurant_search_priority(self):
        c = Client()
        url = reverse('destinations') + '?search=Resto'
        response = c.get(url)
        self.assertEqual(response.status_code, 200)
        # flag should be True when query matches restaurant name
        self.assertTrue(response.context.get('restaurant_priority', False))
        content = response.content.decode()
        # restaurant cards include "Prix moyen" while hotels include "À partir de";
        # restaurants should appear first in the HTML when priority true
        self.assertLess(content.find('Prix moyen'), content.find('À partir de'))
