import csv
from itertools import count


CSV_FILE = "storage/hikes.csv"
VALID_DIFFICULTY = {"easy", "moderate", "hard"}

class Hike:
    
    """
    Represents a single hiking activity.

    Stores the hike name, date, and difficulty level. The date must be
    provided in YYYYMMDD format and difficulty must be one of the allowed
    values defined in VALID_DIFFICULTY.
    """

    def __init__(self, name: str, date: str, difficulty: str):
        
        """
        Initialize a Hike object.

        Args:
            name (str): Name of the hike.
            date (str): Date of the hike in YYYYMMDD format.
            difficulty (str): Difficulty level (easy, moderate, hard).

        Raises:
            ValueError: If the name is empty, the date format is invalid,
                        or the difficulty is not allowed.
        """
        if not name.strip():
            raise ValueError("Name cannot be empty")

        if not len(date.strip())==8 or not date.strip().isdigit():
            raise ValueError("Date must be 8 digits in the format YYYYMMDD")

        if not difficulty.strip() or difficulty.lower() not in VALID_DIFFICULTY:
            raise ValueError(f"Difficulty must be one of {VALID_DIFFICULTY}")

        self.name = name.lower().strip()
        self.date = date.strip()
        self.difficulty = difficulty.lower().strip()

    def to_dict(self,formatted_date:bool=False)-> dict:
        
        """
        Convert the hike object to a dictionary format suitable for CSV writing.

        Returns:
            dict: Dictionary containing hike name, date, and difficulty.
        """
        return {
            "Name": self.name,
            "Date": self.formatted_date if formatted_date else self.date,
            "Difficulty": self.difficulty
        }
    
    @property
    def year(self) -> int:
        return int(self.date[:4])
    
    @property
    def formatted_date(self)-> str:
        return f'{self.date[:4]}-{self.date[4:6]}-{self.date[6:]}'
    

def add_hike(name: str, date: str, difficulty: str) -> bool:
    
    """
    Add a new hike entry to the CSV file.

    Args:
        name (str): Name of the hike.
        date (str): Date in YYYYMMDD format.
        difficulty (str): Difficulty level.

    Returns:
        bool: True if the hike was successfully added.
    """    
    hike = Hike(name, date, difficulty)
    FILE_EXISTS = False
    try:
        with open(CSV_FILE, mode="r"):
            FILE_EXISTS = True
    except FileNotFoundError:
            pass          
    with open(CSV_FILE, mode="a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["Name", "Date", "Difficulty"])
        if not FILE_EXISTS:
            writer.writeheader()
        writer.writerow(hike.to_dict())
    return True

def list_hikes() -> list:
    
    """
    Retrieve all hikes stored in the CSV file.

    Returns:
        list: List of Hike objects. Returns an empty list if no file exists.
    """
    hikes = []
    try:
        with open(CSV_FILE) as file:
            reader = csv.DictReader(file)
            for row in reader:
                hikes.append(Hike(row["Name"], row["Date"], row["Difficulty"]))
    except FileNotFoundError:
        pass
    return hikes

def update_hike(name: str, new_date: str, new_difficulty: str) -> bool:
    
    """
    Update the date and difficulty of an existing hike.

    Args:
        name (str): Name of the hike to update.
        new_date (str): New date in YYYYMMDD format.
        new_difficulty (str): New difficulty level.

    Returns:
        bool: True if the hike was updated, False if the hike was not found.

    Raises:
        ValueError: If the new date or difficulty format is invalid.
    """    
    if new_difficulty.strip().lower() not in VALID_DIFFICULTY:
        raise ValueError("Invalid difficulty")
    if len(new_date.strip()) != 8 or not new_date.strip().isdigit():
        raise ValueError("Date must be 8 digits in the format YYYYMMDD")
    new_date = new_date.strip()

    hikes = list_hikes()
    updated = False
    for hike in hikes:
        if hike.name == name.lower().strip():
            hike.date = new_date
            hike.difficulty = new_difficulty.strip().lower()
            updated = True
            break
    if updated:
        with open(CSV_FILE, mode="w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=["Name", "Date", "Difficulty"])
            writer.writeheader()
            for hike in hikes:
                writer.writerow(hike.to_dict())
            
    return updated

def delete_hike(name: str) -> bool:
    
    """
    Delete a hike from the CSV file.

    Args:
        name (str): Name of the hike to delete.

    Returns:
        bool: True if the hike was deleted, False if not found.
    """
    
    hikes = list_hikes()
    deleted = False
    for hike in hikes:
        if hike.name == name.lower().strip():
            hikes.remove(hike)
            deleted = True
            break
    if deleted:
        with open(CSV_FILE, mode="w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=["Name", "Date", "Difficulty"])
            writer.writeheader()
            for hike in hikes:
                writer.writerow(hike.to_dict())
    return deleted

def filter_hikes_by_difficulty(difficulty: str) -> dict:
    """
    Filter hikes based on difficulty level.

    Args:
        difficulty (str): Difficulty level to filter by (easy, moderate, hard).

    Returns:
        dict: Dictionary containing the difficulty level and a list of hikes
              that match the specified difficulty.
    """
    if difficulty.strip().lower() not in VALID_DIFFICULTY:
        raise ValueError(f"Difficulty must be one of {VALID_DIFFICULTY}")
    
    hikes = list_hikes()
    filtered_hikes = [hike.to_dict(formatted_date=True) for hike in hikes if hike.difficulty == difficulty.strip().lower()]
    
    return {
        "Difficulty": difficulty.strip().lower(),
        "Count": len(filtered_hikes),
        "Hikes": filtered_hikes
    }

def filter_hikes_by_year(year: str) -> dict:
    """
    Filter hikes based on the year they were taken.

    Args:
        year (str): Year to filter by (YYYY).

    Returns:
        dict: Dictionary containing the year and a list of hikes that match
              the specified year.
    """
    if len(year.strip()) != 4 or not year.strip().isdigit():
        raise ValueError("Year must be 4 digits in the format YYYY")
    
    hikes = list_hikes()
    filtered_hikes = [hike.to_dict(formatted_date=True) for hike in hikes if hike.year == int(year.strip())]
    
    return {
        "Year": year.strip(),
        "Count": len(filtered_hikes),
        "Hikes": filtered_hikes
    }

def get_yearly_stats(year: int) -> dict:

    """
    Calculate statistics for hikes in a given year.

    Args:
        year (int): Year to analyze.

    Returns:
        dict: Dictionary containing the year, total hike count,
              difficulty distribution, and hike details.
    """    
    hikes = list_hikes()
    yearly_hikes = [hike.to_dict(formatted_date=True) for hike in hikes if hike.year == year]
    difficulty_count = {"easy": 0, "moderate": 0, "hard": 0}  
    for hike in hikes:
        if year == hike.year:
            difficulty_count[hike.difficulty] += 1
    
    stats = {
        "Year": year,
        "Yearly Hikes Count": len(yearly_hikes),
        "Difficulty Count": difficulty_count,
        "Hikes": yearly_hikes
        }    
    return stats

def summary() -> dict:

    """
    Generate a summary of all recorded hikes.

    Returns:
        dict: Summary including total hike count, difficulty distribution,
              and a list of all hikes.
    """    
    hikes = list_hikes()

    total_hikes = [hike.to_dict(formatted_date=True) for hike in hikes]
    difficulty_count = {"easy": 0, "moderate": 0, "hard": 0}
    for hike in hikes:
        difficulty_count[hike.difficulty] += 1

    summary_data = {
        "Total Hikes Count": len(total_hikes),
        "Difficulty Count": difficulty_count,
        "Total Hikes": total_hikes
    }

    return summary_data


def main():

    """
    Run the command-line interface for the hiking tracker.

    Provides a menu for users to add, list, update, delete hikes,
    view yearly statistics, and display a summary.
    """
    while True:
        print("\nHiking Tracker")
        print("1. Add Hike")
        print("2. List Hikes (raw csv)")
        print("3. Update Hike")
        print("4. Delete Hike")
        print("5. Filter Hikes by Difficulty")
        print("6. Filter Hikes by Year")
        print("7. Yearly Stats")
        print("8. Summary")
        print("9. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            name = input("Enter hike name: ")
            date = input("Enter hike date (YYYYMMDD it will be formatted in the json): ")
            difficulty = input("Enter hike difficulty (easy, moderate, hard): ")
            try:
                add_hike(name, date, difficulty)
                print("Hike added successfully!")
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "2":
            hikes = list_hikes()
            if not hikes:
                print("No hikes found.")
            else:
                for hike in hikes:
                    print(hike.to_dict())

        elif choice == "3":
            name = input("Enter the name of the hike to update: ")
            new_date = input("Enter new date (YYYYMMDD it will be formatted in the json): ")
            new_difficulty = input("Enter new difficulty (easy, moderate, hard): ")
            try:
                if update_hike(name, new_date, new_difficulty):
                    print("Hike updated successfully!")
                else:
                    print("Hike not found.")
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "4":
            name = input("Enter the name of the hike to delete: ")
            if delete_hike(name):
                print(f"Hike '{name}' deleted successfully!")
            else:
                print(f"Hike '{name}' not found.")
        
        elif choice == "5":
            difficulty = input("Enter difficulty to filter by (easy, moderate, hard): ")
            try:
                filtered = filter_hikes_by_difficulty(difficulty)
                print(filtered)
            except ValueError as e:
                print(f"Error: {e}")
        
        elif choice == "6":
            year = input("Enter year to filter by (YYYY): ")
            try:
                filtered = filter_hikes_by_year(year)
                print(filtered)
            except ValueError as e:
                print(f"Error: {e}")
                
        elif choice == "7":
            year = int(input("Enter the year for stats: "))
            stats = get_yearly_stats(year)
            print(stats)

        elif choice == "8":
            summary_data = summary()
            print(summary_data)
                
        elif choice == "9":
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()