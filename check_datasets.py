import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cybersec_project.settings')
django.setup()

from accounts.models import CustomUser
from datasets.models import Dataset

try:
    user = CustomUser.objects.get(username='freshuser')
    datasets = Dataset.objects.filter(uploaded_by=user)
    print('Datasets uploaded by freshuser:')
    if datasets.exists():
        for d in datasets:
            print(f'- ID: {d.id}, Name: {d.name}, File: {d.file.name}')
    else:
        print('No datasets uploaded by freshuser.')
except CustomUser.DoesNotExist:
    print('User freshuser does not exist.')
except Exception as e:
    print(f'Error: {e}')
