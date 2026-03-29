import numpy as np
import pandas as pd
import time
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from ml_pipeline.hyper_heuristic import run_hyper_heuristic_svm

print("Testing 50k Dataset Training Performance")
print("=" * 50)

# Test with 50k dataset
n_samples = 50000
print(f"Testing with {n_samples:,} samples...")

X, y = make_classification(n_samples=n_samples, n_features=20, n_informative=15, n_redundant=5, n_classes=2, random_state=42)
feature_names = [f'feature_{i}' for i in range(X.shape[1])]
df = pd.DataFrame(X, columns=feature_names)
df['attack_type'] = y

X_train, X_test, y_train, y_test = train_test_split(df.drop('attack_type', axis=1), df['attack_type'], test_size=0.2, random_state=42)

preprocessing_info = {
    'features': feature_names,
    'numeric_columns': feature_names,
    'categorical_columns': [],
    'label_encoders': {},
    'target_encoder': None,
    'scaler': None
}

start_time = time.time()
try:
    model_bundle, metrics = run_hyper_heuristic_svm(X_train, y_train, X_test, y_test, preprocessing_info=preprocessing_info, is_regression=False, adversarial_training=False)
    training_time = time.time() - start_time

    print("✅ Training completed successfully!"    print(".2f")
    print(".4f")
    print(f"Selected features: {len(metrics['selected_features'])}")
    print(f"GA Population size: {len([msg for msg in metrics['progress_messages'] if 'population' in msg])}")
    print(f"GA Generations: {len([msg for msg in metrics['progress_messages'] if 'Generation' in msg])}")

    if training_time < 300:
        print("🚀 Excellent performance!")
    else:
        print("🐌 Training took longer than expected")

except Exception as e:
    training_time = time.time() - start_time
    print(f"❌ Training failed after {training_time:.2f} seconds: {str(e)}")
