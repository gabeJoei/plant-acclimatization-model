import initial_process
import feature_extraction

if __name__ == "__main__":
    df = initial_process.initial_process()
    print(df.head())
    