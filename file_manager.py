import json
import os

class FileManager:
    @staticmethod
    def save_results(filename, data):
        try:
            # Ensure the directory exists
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            # Append the new result to the file, each on a new line
            with open(filename, 'a') as f:
                json.dump(data, f)
                f.write('\n')
        except IOError:
            raise IOError("Error writing results to file!")

    @staticmethod
    def load_results(filename):
        if not os.path.exists(filename):
            return []
        try:
            # Read all lines and parse each line as a separate JSON object
            with open(filename, 'r') as f:
                lines = f.readlines()
                # Only attempt to load non-empty lines
                return [json.loads(line) for line in lines if line.strip()]
        except json.JSONDecodeError:
            # Handle empty or corrupted file gracefully
            return []