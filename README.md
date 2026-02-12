# Home Assistant Apps: Volleyball Scoreboard

A professional, real-time volleyball scoreboard designed as a Home Assistant Add-on.

## Features

- **Real-time Updates**: Instant score synchronization across all connected devices using WebSockets.
- **Customizable Teams**: Set custom team names and colors (e.g., Home/Guest or specific club colors).
- **Flexible Scoring**: Support for both **Rally** and **Traditional** scoring modes.
- **Game Management**: 
  - Track serve streaks with optional limits.
  - Built-in game timer with audio warnings (1-minute warning and game over).
- **Versatile Display**:
  - **Mirror Mode**: Flip the display for rear-projection setups.
  - **Fullscreen Mode**: specialized view for large screens and projectors.
- **Mobile Friendly**: Responsive design that works seamlessly on tablets, phones, and desktops.

## Installation

This application is designed to be easily deployed as a Docker container, making it perfect for Home Assistant environments.

### Quick Start (Docker)

1. **Build the container**
   ```bash
   docker build -t volleyball-scoreboard .
   ```

2. **Run the application**
   ```bash
   docker run -d -p 5005:5005 volleyball-scoreboard
   ```

3. **Access the interface**
   Open your browser and navigate to `http://localhost:5005`.

## Usage

The application provides two main views:

1. **Control Panel** (`/`): The main interface for the scorekeeper to update scores, change settings, and manage the game timer.
2. **Scoreboard Display** (`/display`): A clean, read-only view designed for the public display (TV/Projector). This view includes:
   - Large, high-visibility scores.
   - Serve indicators.
   - Timer overlay.
   - Mirror and Fullscreen toggle buttons (hidden automatically when not in use).

## Configuration

You can adjust game settings directly from the web interface, including:
- **Team Details**: Names and primary colors.
- **Rules**: Scoring mode (Rally/Traffic) and serve streak limits.
- **Timer**: Default duration and manual adjustments.
