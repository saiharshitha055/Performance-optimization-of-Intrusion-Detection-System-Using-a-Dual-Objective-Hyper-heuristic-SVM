import numpy as np
import pandas as pd
import time
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from ml_pipeline.hyper_heuristic import run_hyper_heuristic_svm

def test_200k_training():
    """Test training performance on 200k+ sample datasets"""

    print("Testing 200k+ Dataset Training Performance")
    print("=" * 50)

    # Test with very large dataset (200k samples)
    n_samples = 200000
    print(f"\nTesting with {n_samples:,} samples (200k dataset)...")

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

    print(f"Training set: {X_train.shape[0]:,} samples")
    print(f"Test set: {X_test.shape[0]:,} samples")
    print(f"Features: {X_train.shape[1]}")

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

        print("\n✅ Training completed successfully!")
        print(f"Total training time: {training_time:.2f} seconds")
        print(f"Accuracy: {metrics['accuracy']:.4f}")
        print(f"Selected features: {len(metrics['selected_features'])}")
        print(f"GA Population size: {len([msg for msg in metrics['progress_messages'] if 'population' in msg])}")
        print(f"GA Generations: {len([msg for msg in metrics['progress_messages'] if 'Generation' in msg])}")

        # Check if subsampling was used
        if 'scaler' in model_bundle:
            print("✅ StandardScaler included in model bundle")
        else:
            print("❌ StandardScaler missing from model bundle")

        # Performance analysis
        if training_time < 300:  # Less than 5 minutes
            print("🚀 Excellent performance: Training completed in under 5 minutes!")
        elif training_time < 600:  # Less than 10 minutes
            print("⚡ Good performance: Training completed in under 10 minutes!")
        else:
            print("🐌 Training took longer than expected, but completed successfully")

    except Exception as e:
        training_time = time.time() - start_time
        print(f"\n❌ Training failed after {training_time:.2f} seconds: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_200k_training()
