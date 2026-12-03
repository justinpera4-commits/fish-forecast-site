from drafter import *
from dataclasses import dataclass
from bakery import assert_equal


# --------------------------------------------------
# FISHCAST DEFAULTS
# These are starting values based on the project's
# assumed 2025 Newark, Delaware data, not live weather.
# --------------------------------------------------

AVERAGE_TEMP = 56.5
AVERAGE_HIGH = 78.1
AVERAGE_LOW = 35.1
AVERAGE_HUMIDITY = 74
AVERAGE_WIND = 2.7


# --------------------------------------------------
# DATA CLASSES
# --------------------------------------------------

@dataclass
class FishingResult:
    fish_species: str
    season: str
    fishing_time: str
    temperature: float
    humidity: float
    wind_speed: float
    score: float
    rating: str
    recommendation: str


@dataclass
class State:
    fish_species: str
    season: str
    fishing_time: str
    temperature: float
    humidity: float
    wind_speed: float
    past_forecasts: list[FishingResult]
    status: str


# --------------------------------------------------
# SCORING SYSTEM
# The score is made from five categories:
# Temperature: 40 points
# Season:      20 points
# Time:        15 points
# Humidity:    10 points
# Wind:        15 points
# Total:      100 points
#
# The weather scores use gradual formulas instead of
# wide point ranges. This makes small input changes
# affect the final score more often.
# --------------------------------------------------

def temperature_score(fish_species: str,
                      temperature: float) -> float:
    """Give a higher score when temperature is near the species' preferred range."""

    # Approximate target temperatures for this project's scoring model.
    # These are estimates, not guarantees about fish behavior.
    if fish_species == "Bass":
        target = 70
    elif fish_species == "Trout":
        target = 55
    elif fish_species == "Catfish":
        target = 75
    else:  # Crappie
        target = 65

    points = 40 - abs(temperature - target) * 1.6
    return max(0, min(40, round(points, 1)))


def season_score(fish_species: str, season: str) -> int:
    """Give each fish species a different seasonal preference."""

    seasonal_points = {
        "Bass": {
            "Spring": 20, "Summer": 16, "Fall": 19, "Winter": 12
        },
        "Trout": {
            "Spring": 18, "Summer": 12, "Fall": 20, "Winter": 16
        },
        "Catfish": {
            "Spring": 17, "Summer": 20, "Fall": 16, "Winter": 11
        },
        "Crappie": {
            "Spring": 20, "Summer": 14, "Fall": 19, "Winter": 12
        }
    }

    return seasonal_points[fish_species][season]


def time_score(fishing_time: str,
               fish_species: str = "Bass") -> int:
    """Score the time of day, with slightly different values by fish species."""

    time_points = {
        "Bass": {
            "Early Morning": 15, "Afternoon": 10, "Evening": 14
        },
        "Trout": {
            "Early Morning": 14, "Afternoon": 11, "Evening": 12
        },
        "Catfish": {
            "Early Morning": 13, "Afternoon": 11, "Evening": 15
        },
        "Crappie": {
            "Early Morning": 15, "Afternoon": 10, "Evening": 13
        }
    }

    return time_points[fish_species][fishing_time]


def humidity_score(humidity: float) -> float:
    """Score humidity gradually, with the highest score near 65 percent."""

    points = 10 - abs(humidity - 65) * 0.18
    return max(0, min(10, round(points, 1)))


def wind_score(wind_speed: float) -> float:
    """Score wind gradually, with the highest score near 2 MPH."""

    points = 15 - abs(wind_speed - 2) * 1.8
    return max(0, min(15, round(points, 1)))


def weather_score(humidity: float, wind_speed: float) -> float:
    """Combine the humidity and wind scores."""

    return humidity_score(humidity) + wind_score(wind_speed)


# --------------------------------------------------
# RATING AND RECOMMENDATION
# --------------------------------------------------

def get_rating(score: int) -> str:
    """Convert the total score into a fishing rating."""

    if score >= 85:
        return "Excellent"
    elif score >= 70:
        return "Good"
    elif score >= 55:
        return "Fair"
    elif score >= 40:
        return "Poor"
    else:
        return "Very Poor"


def get_recommendation(rating: str) -> str:
    """Give fishing advice based on the rating."""

    if rating == "Excellent":
        return "These estimated conditions look very favorable for fishing!"
    elif rating == "Good":
        return "These conditions look promising. Fishing is worth considering."
    elif rating == "Fair":
        return "Conditions are mixed, but you may still have some luck."
    elif rating == "Poor":
        return "Some conditions may make fishing more challenging."
    else:
        return "The conditions may make fishing difficult. Consider another time."



# --------------------------------------------------
# TOTAL SCORE
# --------------------------------------------------

def calculate_score(fish_species: str,
                    season: str,
                    fishing_time: str,
                    temperature: float,
                    humidity: float,
                    wind_speed: float) -> float:
    """Add the five scoring categories to create a score out of 100."""

    temperature_points = temperature_score(fish_species, temperature)
    season_points = season_score(fish_species, season)
    time_points = time_score(fishing_time, fish_species)
    humidity_points = humidity_score(humidity)
    wind_points = wind_score(wind_speed)

    total = (temperature_points + season_points + time_points
             + humidity_points + wind_points)
    return round(total, 1)


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@route
def index(state: State) -> Page:
    return Page(state, [
        Header("FishCast", style_color="#087e8b"),
        Header("Find your fishing forecast", 2,
               style_color="#145374"),
        Div(
            Text("Welcome to FishCast!",
                 style_color="#087e8b",
                 style_font_size="22px",
                 style_font_weight="bold"),
            "Choose a fish species and enter your fishing conditions "
            "to receive a score out of 100.",
            style_background_color="#e8f7f8",
            style_border="2px solid #8ac6c8",
            style_border_radius="12px",
            style_padding="16px",
            style_margin="10px 0"
        ),
        Text("Location: Newark, Delaware",
             style_color="#145374",
             style_font_weight="bold"),
        Text("The starting weather values are assumed from the project's "
             "2025 data. You can change them before calculating a forecast.",
             style_color="#555555"),
        Button("Choose Your Fish", "fish_selection",
               style_background_color="#087e8b",
               style_color="white",
               style_padding="10px",
               style_border_radius="8px"),
        Button("Previous Results", "previous_results",
               style_background_color="#145374",
               style_color="white",
               style_padding="10px",
               style_border_radius="8px")
    ])


# --------------------------------------------------
# FISH SELECTION PAGE
# --------------------------------------------------

@route
def fish_selection(state: State) -> Page:
    return Page(state, [
        Header("Choose Your Fishing Conditions",
               style_color="#087e8b"),
        Text(state.status, style_color="#b7791f"),
        Div(
            "Select the fish and conditions you want to check. "
            "Try changing one input at a time to see how the score responds.",
            style_background_color="#eef8fb",
            style_border="1px solid #8ac6c8",
            style_border_radius="8px",
            style_padding="12px",
            style_margin="8px 0"
        ),

        Header("1. Fish Species", 3, style_color="#145374"),
        SelectBox(
            "fish_species",
            ["Bass", "Trout", "Catfish", "Crappie"],
            state.fish_species
        ),

        Header("2. Season", 3, style_color="#145374"),
        SelectBox(
            "season",
            ["Spring", "Summer", "Fall", "Winter"],
            state.season
        ),

        Header("3. Time of Day", 3, style_color="#145374"),
        SelectBox(
            "fishing_time",
            ["Early Morning", "Afternoon", "Evening"],
            state.fishing_time
        ),

        Header("4. Weather Conditions", 3, style_color="#145374"),
        Text("Temperature (Fahrenheit):",
             style_color="#087e8b",
             style_font_weight="bold"),
        TextBox("temperature", kind="number",
                default_value=state.temperature),

        Text("Humidity percentage:",
             style_color="#087e8b",
             style_font_weight="bold"),
        TextBox("humidity", kind="number",
                default_value=state.humidity),

        Text("Wind speed (MPH):",
             style_color="#087e8b",
             style_font_weight="bold"),
        TextBox("wind_speed", kind="number",
                default_value=state.wind_speed),

        Button("Calculate Forecast", "calculate_forecast",
               style_background_color="#16803c",
               style_color="white",
               style_padding="10px",
               style_border_radius="8px"),
        Button("Home", "index",
               style_background_color="#145374",
               style_color="white",
               style_padding="10px",
               style_border_radius="8px")
    ])


# --------------------------------------------------
# CALCULATE FORECAST
# --------------------------------------------------

@route
def calculate_forecast(state: State,
                       fish_species: str,
                       season: str,
                       fishing_time: str,
                       temperature: float,
                       humidity: float,
                       wind_speed: float) -> Page:

    # Save the selected values.
    state.fish_species = fish_species
    state.season = season
    state.fishing_time = fishing_time
    state.temperature = temperature
    state.humidity = humidity
    state.wind_speed = wind_speed

    # Check that the weather inputs are reasonable.
    if temperature < -20 or temperature > 130:
        state.status = "Please enter a temperature between -20 and 130 F."
        return fish_selection(state)

    if humidity < 0 or humidity > 100:
        state.status = "Humidity must be between 0 and 100 percent."
        return fish_selection(state)

    if wind_speed < 0 or wind_speed > 100:
        state.status = "Wind speed must be between 0 and 100 MPH."
        return fish_selection(state)

    # Calculate the score using all five categories.
    total_score = calculate_score(
        fish_species,
        season,
        fishing_time,
        temperature,
        humidity,
        wind_speed
    )

    rating = get_rating(total_score)
    recommendation = get_recommendation(rating)

    # Save this forecast in the history list.
    new_result = FishingResult(
        fish_species,
        season,
        fishing_time,
        temperature,
        humidity,
        wind_speed,
        total_score,
        rating,
        recommendation
    )

    state.past_forecasts.append(new_result)
    state.status = "Your fishing forecast is ready!"

    return results(state)


# --------------------------------------------------
# RESULTS PAGE
# --------------------------------------------------

@route
def results(state: State) -> Page:

    if len(state.past_forecasts) == 0:
        return fish_selection(state)

    latest = state.past_forecasts[-1]

    return Page(state, [
        Header("Your Fishing Forecast", style_color="#087e8b"),
        Text(state.status, style_color="#16803c"),

        Div(
            Header(latest.rating, 2, style_color="#087e8b"),
            Text(str(latest.score) + " / 100",
                 style_color="#087e8b",
                 style_font_size="30px",
                 style_font_weight="bold"),
            latest.recommendation,
            style_background_color="#f0f8fa",
            style_border="2px solid #8ac6c8",
            style_border_radius="12px",
            style_padding="16px",
            style_margin="10px 0"
        ),

        Header("Your Selected Conditions", 2,
               style_color="#145374"),
        Div(
            Text("Location: Newark, Delaware"),
            Text("Fish: " + latest.fish_species),
            Text("Season: " + latest.season),
            Text("Time: " + latest.fishing_time),
            Text("Temperature: " + str(latest.temperature) + " F"),
            Text("Humidity: " + str(latest.humidity) + "%"),
            Text("Wind: " + str(latest.wind_speed) + " MPH"),
            style_background_color="#f4f7fa",
            style_border="1px solid #c7d6df",
            style_border_radius="8px",
            style_padding="12px",
            style_margin="8px 0"
        ),

        Header("Score Breakdown", 2, style_color="#145374"),
        Div(
            Text("Temperature: " + str(temperature_score(
                latest.fish_species, latest.temperature)) + " / 40"),
            Text("Season: " + str(season_score(
                latest.fish_species, latest.season)) + " / 20"),
            Text("Time of Day: " + str(time_score(
                latest.fishing_time, latest.fish_species)) + " / 15"),
            Text("Humidity: " + str(humidity_score(
                latest.humidity)) + " / 10"),
            Text("Wind: " + str(wind_score(
                latest.wind_speed)) + " / 15"),
            style_background_color="#e8f7f8",
            style_border="1px solid #8ac6c8",
            style_border_radius="8px",
            style_padding="12px",
            style_margin="8px 0"
        ),

        Text("Scores are estimates based on this project's scoring model, "
             "not a guarantee of fishing success.",
             style_color="#666666",
             style_font_size="13px"),

        Button("Try Another Forecast", "fish_selection",
               style_background_color="#087e8b",
               style_color="white",
               style_padding="10px",
               style_border_radius="8px"),
        Button("Previous Results", "previous_results",
               style_background_color="#145374",
               style_color="white",
               style_padding="10px",
               style_border_radius="8px"),
        Button("Home", "index")
    ])


# --------------------------------------------------
# PREVIOUS RESULTS PAGE
# --------------------------------------------------

@route
def previous_results(state: State) -> Page:
    """Show saved forecasts with each detail on its own line."""

    content = [
        Header("Previous Fishing Results", style_color="#087e8b"),
        "Your saved forecasts are shown below, newest first.\n\n"
    ]

    if len(state.past_forecasts) == 0:
        content.append("You do not have any previous forecasts yet.\n")
    else:
        # Show the newest forecast first.
        for number, forecast in enumerate(reversed(state.past_forecasts), 1):
            content.append(
                Header("Forecast " + str(number), 2,
                       style_color="#145374")
            )

            # A newline after every string forces the next detail onto a new line.
            content.append("Fish Species: " + forecast.fish_species + "\n")
            content.append("Season: " + forecast.season + "\n")
            content.append("Time of Day: " + forecast.fishing_time + "\n")
            content.append("Temperature: " + str(forecast.temperature) + " F\n")
            content.append("Humidity: " + str(forecast.humidity) + "%\n")
            content.append("Wind Speed: " + str(forecast.wind_speed) + " MPH\n")
            content.append("Score: " + str(forecast.score) + " / 100\n")
            content.append("Rating: " + forecast.rating + "\n")
            content.append(forecast.recommendation + "\n\n\n")

    content.append(LineBreak())
    content.append(Button("Choose Another Fish", "fish_selection"))
    content.append(Button("Clear History", "clear_history"))
    content.append(Button("Home", "index"))

    return Page(state, content)


# --------------------------------------------------
# CLEAR HISTORY
# --------------------------------------------------

@route
def clear_history(state: State) -> Page:
    state.past_forecasts = []
    state.status = "Your history has been cleared."
    return previous_results(state)


# --------------------------------------------------
# TESTS
# --------------------------------------------------

assert_equal(get_rating(90), "Excellent")
assert_equal(get_rating(75), "Good")
assert_equal(get_rating(60), "Fair")
assert_equal(get_rating(45), "Poor")
assert_equal(get_rating(20), "Very Poor")

assert_equal(season_score("Bass", "Fall"), 19)
assert_equal(season_score("Catfish", "Summer"), 20)

assert_equal(time_score("Early Morning"), 15)
assert_equal(time_score("Afternoon"), 10)
assert_equal(time_score("Evening"), 14)

assert_equal(humidity_score(65), 10)
assert_equal(wind_score(2), 15)
assert_equal(weather_score(65, 2), 25)

assert_equal(temperature_score("Bass", 70), 40)
assert_equal(temperature_score("Bass", 60), 24)
assert_equal(temperature_score("Trout", 55), 40)

# These tests check that changing inputs can change the score.
assert_equal(
    calculate_score("Bass", "Fall", "Early Morning", 70, 65, 2) >
    calculate_score("Bass", "Fall", "Early Morning", 60, 65, 2),
    True
)
assert_equal(
    calculate_score("Bass", "Fall", "Early Morning", 70, 65, 2) !=
    calculate_score("Bass", "Summer", "Afternoon", 70, 85, 8),
    True
)


# --------------------------------------------------
# START WEBSITE
# --------------------------------------------------

start_server(State(
    "Bass",
    "Fall",
    "Early Morning",
    AVERAGE_TEMP,
    AVERAGE_HUMIDITY,
    AVERAGE_WIND,
    [],
    "Welcome to FishCast!"
))
