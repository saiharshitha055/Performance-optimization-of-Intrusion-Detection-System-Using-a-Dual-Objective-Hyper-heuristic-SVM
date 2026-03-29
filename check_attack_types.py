import os
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cybersec.settings')
django.setup()

from ml_pipeline.models import DetectionRecord

# Check current attack_type values
records = DetectionRecord.objects.all()[:10]
print('Sample attack_type values:')
for r in records:
    print(f'ID {r.id}: {repr(r.attack_type)}')

# Count records with numeric attack_type
numeric_count = 0
for r in DetectionRecord.objects.all():
    try:
        int(r.attack_type)
        numeric_count += 1
    except ValueError:
        pass

print(f'Total records with numeric attack_type: {numeric_count}')
