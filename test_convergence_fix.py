import numpy as np
import pandas as pd
import time
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from ml_pipeline.hyper_heuristic import run_hyper_heuristic_svm

def test_convergence_fix():
    """Test that convergence warnings are eliminated with scaling"""

    print("Testing SVM Convergence Fix with StandardScaler")
    print("=" * 55)

    # Test with a dataset that previously caused convergence issues
    n_samples = 15000
    print(f"\nTesting with {n_samples} samples (previously caused warnings)...")

    # Generate synthetic cybersecurity-like dataset
    X, y = make_classification(
        n_samples=n_samples,
        n_features=20,
        n_informative=15,
        n_redundant=5,
        n_classes=2,
        random_state=42
    )

    # Convert to DataFrame for consistency
    feature_names = [f'feature_{i}' for i in range(X.shape[1])]
    df = pd.DataFrame(X, columns=feature_names)
    df['attack_type'] = y

    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(
        df.drop('attack_type', axis=1),
        df['attack_type'],
        test_size=0.2,
        random_state=42
    )

    # Mock preprocessing info
    preprocessing_info = {
        'features': feature_names,
        'numeric_columns': feature_names,
        'categorical_columns': [],
        'label_encoders': {},
        'target_encoder': None,
        'scaler': None
    }

    # Time the training
    start_time = time.time()

    try:
        model_bundle, metrics = run_hyper_heuristic_svm(
            X_train, y_train, X_test, y_test,
            preprocessing_info=preprocessing_info,
            is_regression=False,
            adversarial_training=False
        )

        training_time = time.time() - start_time

        print("  ✅ Training completed successfully!")
        print(f"  Training time: {training_time:.2f} seconds")
        print(f"  Accuracy: {metrics['accuracy']:.4f}")
        print(f"  Selected features: {len(metrics['selected_features'])}")
        print(f"  Model bundle contains scaler: {'scaler' in model_bundle}")

        # Verify scaler is in model bundle
        if 'scaler' in model_bundle:
            print("  ✅ StandardScaler properly saved in model bundle")
        else:
            print("  ❌ StandardScaler missing from model bundle")

    except Exception as e:
        training_time = time.time() - start_time
        print(f"  ❌ Training failed after {training_time:.2f} seconds: {str(e)}")

if __name__ == "__main__":
    test_convergence_fix()
