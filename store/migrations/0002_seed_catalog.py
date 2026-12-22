from django.db import migrations

LOOKS = [
    ("women", "Luxury", "奢华", "Belted camel coat", "驼色系带大衣", 249, 1799, 21),
    ("men", "Luxury", "奢华", "Tailored suit", "修身西装", 329, 2399, 9),
    ("women", "Essentials", "简约", "Graphic cotton tee", "印花棉质短袖", 39, 279, 4),
    ("men", "Essentials", "简约", "Classic white tee", "经典白色短袖", 29, 209, 13),
    ("women", "Premium", "臻选", "Black biker jacket", "黑色机车夹克", 199, 1449, 11),
    ("men", "Premium", "臻选", "Black zip jacket", "黑色拉链夹克", 189, 1369, 10),
    ("women", "Streetwear", "街头", "Saffron tracksuit", "明黄色运动套装", 99, 719, 5),
    ("men", "Streetwear", "街头", "Panel windbreaker", "拼色防风夹克", 89, 649, 14),
]


def add_looks(apps, schema_editor):
    Product = apps.get_model('store', 'Product')
    for department, style, _, name, name_zh, usd, cny, photo in LOOKS:
        Product.objects.using(schema_editor.connection.alias).create(
            department=department, style=style, name=name, name_zh=name_zh,
            usd=usd, cny=cny, sample_photo=f'store/{photo}.jpg',
        )


class Migration(migrations.Migration):
    dependencies = [('store', '0001_initial')]
    operations = [migrations.RunPython(add_looks)]
