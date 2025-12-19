import os
import json
import datetime
from rich.console import Console
from rich.panel import Panel
from rich.columns import Columns
import time

console = Console()
SCHEDULE_FOLDER = "."

def load_schedule(day):
    """Loads only the JSON file for the selected day."""
    file_path = os.path.join(SCHEDULE_FOLDER, f"{day}.json")
    
    if not os.path.exists(file_path):
        return {}
    
    with open(file_path, "r") as file:
        return json.load(file)

# ----- ROOMS -----
rooms = [
    "101","102","103","104","105","106","107","108",
    "201","202","203","204","205","206","207","208","209",
    "301","302","303","304","305","306","307","308","309", "310"
]

special_rooms = {
    "102": "IBE Faculty Office\nThis room is unavailable because it is dedicated exclusively for faculty members of the Institute of Basic Education for academic consultations and administrative work.",
    "104": "Food Hub\nThis room is unavailable as it functions as the institution's food service area, intended for dining and food preparation rather than academic use.",
    "108": "Chemistry Laboratory\nThis room is unavailable due to its purpose as a designated laboratory for chemistry experiments and instructional laboratory work, requiring controlled access for safety.",
    "205": "Educational Technology Room\nThis room is unavailable as it is reserved for instructional sessions and activities involving educational technologies, equipment demonstrations, and digital learning tools.",
    "301": "Audio Visual Room (AVR)\nThis room is unavailable as it is a designated multimedia facility used for scheduled presentations, seminars, and audiovisual-supported academic activities.",
    "303": "Property and Supply Office\nThis room is unavailable because it serves as the main office for managing institutional assets, supplies, and equipment, and is restricted to authorized personnel only.",
    "305": "PSO & ICTO Stockroom\nThis room is unavailable as it functions as a secured storage area for the Property and Supply Office and the ICTO, containing institutional inventory and equipment not accessible to students.",
    "306": "Information and Communication Technology Office (ICTO)\nThis room is unavailable because it is an operational office for managing campus information systems, technical support, and ICT services, providing limited access to staff only."
}

class VacantFinder:
    def __init__(self):
        self.day = datetime.datetime.today().strftime("%A").lower()
        self.room_schedules = load_schedule(self.day)
        self.output_content = ""
        self.current_mode = "menu"  # "menu", "input", "view"
        self.input_prompt = ""
        self.user_input = ""
        
    def display_interface(self):
        """Display the entire interface with two panels"""
        console.clear()
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Create two columns for side-by-side display
        left_panel = self.create_left_panel()
        right_panel = self.create_right_panel()
        
        # Display them side by side
        console.print(Columns([left_panel, right_panel], width=40, equal=True, expand=True))
        
        # Display input area
        if self.current_mode == "input":
            console.print(f"\n{self.input_prompt}", style="bold cyan", end="")
            return input()  # Regular input here
        elif self.current_mode == "menu":
            console.print("\n[bold cyan]Choose an option (0-3): [/bold cyan]", end="")
            return input()
        
        return ""
    
    def create_left_panel(self):
        """Create the left panel (menu)"""
        menu_content = f"""
 [bold green]Vacant Finder v1.0.0[/bold green]
 [italic]by GROUP 1[/italic]

 [bold]Current Day:[/bold] {self.day.capitalize():<19} 


 [bold yellow]MAIN MENU[/bold yellow]

 [1] Find Vacant Room 
 [2] Check Room Schedule 
 [3] Change Day 
 [0] Exit 

"""
        
        return Panel(
            menu_content,
            title="[bold blue]MENU[/bold blue]",
            border_style="blue",
            padding=(0, 1)
        )
    
    def create_right_panel(self):
        """Create the right panel (output)"""
        if self.output_content:
            content = self.output_content
        else:
            content = "[dim]Output will appear here...\n\nSelect an option from the menu[/dim]"
        
        return Panel(
            content,
            title="[bold green]OUTPUT[/bold green]",
            border_style="green",
            padding=(1, 2)
        )
    
    def clear_output(self):
        """Clear the output content"""
        self.output_content = ""
    
    def add_output(self, text):
        """Add text to output content"""
        self.output_content += text + "\n"
    
    def ampm_to_24(self, time_str):
        """Convert AM/PM time to 24-hour format"""
        time_str = time_str.replace(" ", "")
        
        if time_str.lower().endswith("am") or time_str.lower().endswith("pm"):
            time_str = time_str[:-2] + " " + time_str[-2:]
        
        try:
            t = datetime.datetime.strptime(time_str, "%I:%M %p")
            return t.strftime("%H:%M")
        except ValueError:
            return None
    
    def to_ampm(self, time_str):
        """Convert 24-hour time to AM/PM format"""
        try:
            t = datetime.datetime.strptime(time_str.strip(), "%H:%M")
            return t.strftime("%I:%M %p").lstrip("0")
        except ValueError:
            return None
    
    def to_minutes(self, t):
        """Convert HH:MM to minutes"""
        h, m = map(int, t.split(":"))
        return h * 60 + m
    
    def check_special_room(self, room):
        """Check if room is permanently unavailable"""
        if room in special_rooms:
            self.add_output(f"⚠ [bold red]ROOM {room} CANNOT BE VACANT[/bold red] ⚠")
            self.add_output("─" * 40)
            self.add_output(special_rooms[room])
            return True
        return False
    
    def validate_time_block(self, time_block):
        """Validate time block input"""
        try:
            time_block = time_block.replace(" ", "")
            start_str, end_str = time_block.split("-")
            
            start_24 = self.ampm_to_24(start_str)
            end_24 = self.ampm_to_24(end_str)
            
            if start_24 is None:
                return False, "Invalid start time format."
            if end_24 is None:
                return False, "Invalid end time format."
            
            s_h, s_m = map(int, start_24.split(":"))
            e_h, e_m = map(int, end_24.split(":"))
            
            start_min = s_h * 60 + s_m
            end_min = e_h * 60 + e_m
            
            if start_min >= end_min:
                return False, "Start time must be before end time."
            
            return True, (start_24, end_24)
        except Exception:
            return False, "Format must be like: 1:00PM-3:00PM or 1:00PM - 3:00PM"
    
    def view_room_schedule(self):
        """View schedule for a specific room"""
        self.clear_output()
        self.add_output(f"[bold cyan]Check Room Schedule[/bold cyan]")
        self.add_output("─" * 30)
        
        self.current_mode = "input"
        self.input_prompt = "Enter Room Number (0 to cancel): "
        console.clear()
        
        # Display interface and get input
        room = self.display_interface()
        
        self.current_mode = "menu"
        
        if room == "0":
            self.clear_output()
            self.add_output("[yellow]Cancelled.[/yellow]")
            return
        
        if room == "":
            self.add_output("[red]Invalid input: No room entered.[/red]")
            return
        
        if room not in rooms:
            self.add_output("[red]Room does not exist.[/red]")
            return
        
        if self.check_special_room(room):
            return
        
        self.clear_output()
        self.add_output(f"[bold]Schedules for Room {room} on {self.day.capitalize()}[/bold]")
        self.add_output("─" * 40)
        
        room_data = self.room_schedules.get(room, [])
        if not room_data:
            self.add_output("[yellow]No schedules.[/yellow]")
        else:
            sorted_schedule = sorted(room_data, key=lambda x: x[0])
            for i, (start, end) in enumerate(sorted_schedule, 1):
                self.add_output(f"[bold]{i:2}.[/bold] {self.to_ampm(start)} - {self.to_ampm(end)}")
    
    def find_vacant_room(self):
        """Find vacant rooms for a given time block"""
        self.clear_output()
        self.add_output(f"[bold cyan]Find Vacant Room[/bold cyan]")
        self.add_output("─" * 30)
        self.add_output("[dim]Example: 1:00PM-3:00PM or 1:00 PM - 3:00 PM[/dim]")
        
        self.current_mode = "input"
        self.input_prompt = "Enter time block (0 to cancel): "
        console.clear()
        
        # Display interface and get input
        time_block = self.display_interface()
        
        self.current_mode = "menu"
        
        if time_block == "0":
            self.clear_output()
            self.add_output("[yellow]Cancelled.[/yellow]")
            return
        
        if time_block == "":
            self.add_output("[red]Invalid input: No time block entered.[/red]")
            return
        
        valid, result = self.validate_time_block(time_block)
        if not valid:
            self.add_output(f"[red]Invalid input: {result}[/red]")
            return
        
        start_input, end_input = result
        start_min = self.to_minutes(start_input)
        end_min = self.to_minutes(end_input)
        
        available_rooms = []
        for room in rooms:
            if room in special_rooms:
                continue
            
            is_available = True
            if room in self.room_schedules:
                for schedule in self.room_schedules[room]:
                    s_start = self.to_minutes(schedule[0])
                    s_end = self.to_minutes(schedule[1])
                    
                    if (start_min < s_end) and (s_start < end_min):
                        is_available = False
                        break
            
            if is_available:
                available_rooms.append(room)
        
        self.clear_output()
        self.add_output(f"[bold]Available Rooms from {self.to_ampm(start_input)} to {self.to_ampm(end_input)}[/bold]")
        self.add_output(f"[italic]on {self.day.capitalize()}[/italic]")
        self.add_output("─" * 50)
        
        if available_rooms:
            # Display in 3 columns for better layout
            col1, col2, col3 = [], [], []
            for i, r in enumerate(available_rooms):
                if i % 3 == 0:
                    col1.append(f"• {r}")
                elif i % 3 == 1:
                    col2.append(f"• {r}")
                else:
                    col3.append(f"• {r}")
            
            # Create columns display
            max_len = max(len(col1), len(col2), len(col3))
            col1.extend([""] * (max_len - len(col1)))
            col2.extend([""] * (max_len - len(col2)))
            col3.extend([""] * (max_len - len(col3)))
            
            for c1, c2, c3 in zip(col1, col2, col3):
                line = f"{c1:<15} {c2:<15} {c3:<15}"
                if line.strip():
                    self.add_output(line)
        else:
            self.add_output("[yellow]No rooms available.[/yellow]")
    
    def change_day(self):
        """Change the current day"""
        self.clear_output()
        self.add_output("[bold cyan]Change Day[/bold cyan]")
        self.add_output("─" * 30)
        self.add_output("[dim]Options: Monday, Tuesday, Wednesday, Thursday, Friday, Saturday[/dim]")
        
        self.current_mode = "input"
        self.input_prompt = "Enter day (0 to cancel): "
        console.clear()
        
        # Display interface and get input
        new_day = self.display_interface().strip().lower()
        
        self.current_mode = "menu"
        
        if new_day == "0":
            self.clear_output()
            self.add_output("[yellow]Cancelled.[/yellow]")
            return
        
        valid_days = ["monday","tuesday","wednesday","thursday","friday","saturday"]
        
        if new_day in valid_days:
            self.day = new_day
            self.room_schedules = load_schedule(self.day)
            self.clear_output()
            self.add_output(f"[green]✓ Day changed to: {self.day.capitalize()}[/green]")
        else:
            self.add_output("[red]Invalid day. Please enter a valid day.[/red]")
    
    def run(self):
        """Main application loop"""
        while True:
            # Display the interface
            user_input = self.display_interface()
            
            # Process menu choice
            if self.current_mode == "menu":
                if user_input == "0":
                    console.print("\n[green]Exiting program...[/green]")
                    time.sleep(1)
                    break
                elif user_input == "1":
                    self.find_vacant_room()
                elif user_input == "2":
                    self.view_room_schedule()
                elif user_input == "3":
                    self.change_day()
                else:
                    if user_input:  # Only show error if something was entered
                        self.clear_output()
                        self.add_output(f"[red]Invalid choice '{user_input}'. Please enter 0-3.[/red]")
                        time.sleep(1)

if __name__ == "__main__":
    try:
        app = VacantFinder()
        app.run()
    except KeyboardInterrupt:
        console.print("\n[yellow]Program interrupted. Exiting...[/yellow]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")