from products.models import ProductType, ProductSubtype

print("ProductTypes:")
for pt in ProductType.objects.all():
    print(f"{pt.type_id}: {pt.name}")

print("\nProductSubtypes:")
for ps in ProductSubtype.objects.all():
    print(f"{ps.subtype_id}: {ps.name} -> {ps.product_type.name}")
