import initial_process
import feature_extraction
import inject_synthetic_boundary
import stress_label

if __name__ == "__main__":
    df = initial_process.initial_process()
    print("Initial processing completed. Data shape:", df.shape)
    df = inject_synthetic_boundary.inject_synthetic_boundary(df)
    print("Synthetic boundary injection completed. Data shape:", df.shape)
    df = feature_extraction.feature_extraction()
    print("Feature extraction completed. Data shape:", df.shape)
    df = stress_label.stress_labeling()
    print("Stress labeling completed. Data shape:", df.shape)
    print(df.head())
    