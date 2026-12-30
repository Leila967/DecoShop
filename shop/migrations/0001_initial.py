

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Article',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nom', models.CharField(max_length=200)),
                ('description', models.TextField(blank=True)),
                ('piece', models.CharField(choices=[('salon', 'Salon'), ('salon_marocain', 'Salon Marocain'), ('chambre', 'Chambre'), ('cuisine', 'Cuisine'), ('salle_de_bain', 'Salle de bain')], max_length=30)),
                ('categorie', models.CharField(choices=[('luminaires', 'Luminaires'), ('textiles', 'Textiles'), ('vases', 'Vases'), ('cadres', 'Cadres'), ('miroirs', 'Miroirs')], max_length=30)),
                ('style', models.CharField(choices=[('moderne', 'Moderne'), ('boheme', 'Bohème'), ('classique', 'Classique')], max_length=30)),
                ('image_url', models.URLField(blank=True, null=True)),
            ],
        ),
        migrations.CreateModel(
            name='Magasin',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nom', models.CharField(max_length=150)),
                ('type_magasin', models.CharField(choices=[('physique', 'Magasin physique'), ('en_ligne', 'Magasin en ligne')], max_length=20)),
                ('adresse', models.CharField(blank=True, max_length=255, null=True)),
                ('site_web', models.URLField(blank=True, null=True)),
                ('latitude', models.FloatField(blank=True, null=True)),
                ('longitude', models.FloatField(blank=True, null=True)),
            ],
        ),
        migrations.CreateModel(
            name='Offre',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('prix', models.DecimalField(decimal_places=2, max_digits=10)),
                ('disponibilite', models.CharField(default='En stock', max_length=50)),
                ('lien_produit', models.URLField(blank=True, null=True)),
                ('date_mise_a_jour', models.DateTimeField(auto_now=True)),
                ('article', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='offres', to='shop.article')),
                ('magasin', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='offres', to='shop.magasin')),
            ],
            options={
                'ordering': ['prix'],
            },
        ),
    ]
