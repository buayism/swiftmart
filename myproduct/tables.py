from datetime import datetime, timezone
import django_tables2 as tables
from .models import ProcessedFitem
from datetime import datetime, timedelta

# class ProcessedFitemTable(tables.Table):
#     class Meta:
#         model = ProcessedFitem
#         template_name = "django_tables2/bootstrap.html"
#         fields = ("processed_food_item", "processed_by", "processed_at")
#         row_attrs = {
#             "class": lambda record: "table-success" if record.processed_at.date() >= (
#                 datetime.now() - timedelta(days=7)
#             ).date() else ""
#         }

class ProcessedFitemTable(tables.Table):
    processed_food_item__product__name = tables.Column(verbose_name='Item')  
    processed_food_item__quantity = tables.Column(verbose_name='Quantity')
    processed_food_item__product__quantity = tables.Column(verbose_name='Current Quantity')
    processed_by__username = tables.Column(verbose_name='Processed By')
    processed_at = tables.Column(verbose_name='Date')

    class Meta:
        model = ProcessedFitem
        template_name = "django_tables2/bootstrap.html"
        fields = (
            "processed_food_item__product__name",
            "processed_food_item__quantity",
            "processed_food_item__product__quantity",
            "processed_by__profile__full_names",
            "processed_at",
        )