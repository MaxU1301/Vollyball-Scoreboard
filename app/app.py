from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import time
from datetime import datetime, timedelta

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app, async_mode='eventlet', cors_allowed_origins="*")

# Game State
game_state = {
    'team_a_score': 0,
    'team_b_score': 0,
    'team_a_name': 'Team A (Red)',
    'team_b_name': 'Team B (Blue)',
    'team_a_color': '#e74c3c',
    'team_b_color': '#3498db',
    'timer_end_timestamp': None, # Unix timestamp when game ends
    'timer_duration': 20 * 60,   # Default 20 minutes (in seconds)
    'timer_running': False,
    'serve_streak': 0,
    'serve_streak_limit': 5,
    'serving_team': None, # 'A' or 'B'
    'scoring_mode': 'rally' # 'rally' or 'traditional'
}

@app.route('/')
def remote():
    return render_template('remote.html')

@app.route('/display')
def display():
    return render_template('display.html')

@socketio.on('connect')
def handle_connect():
    emit('update_state', game_state)

@socketio.on('update_settings')
def handle_settings(data):
    game_state['team_a_name'] = data.get('team_a_name', game_state['team_a_name'])
    game_state['team_b_name'] = data.get('team_b_name', game_state['team_b_name'])
    game_state['team_a_color'] = data.get('team_a_color', game_state['team_a_color'])
    game_state['team_b_color'] = data.get('team_b_color', game_state['team_b_color'])
    game_state['scoring_mode'] = data.get('scoring_mode', game_state['scoring_mode'])
    
    if 'serve_streak_limit' in data:
        try:
            game_state['serve_streak_limit'] = int(data['serve_streak_limit'])
        except ValueError:
            pass
    
    if 'timer_duration' in data:
        try:
            new_duration = int(data['timer_duration']) * 60
            game_state['timer_duration'] = new_duration
        except ValueError:
            pass # Ignore invalid input
            
    emit('update_state', game_state, broadcast=True)

@socketio.on('reset_score')
def handle_reset_score():
    game_state['team_a_score'] = 0
    game_state['team_b_score'] = 0
    game_state['serve_streak'] = 0
    game_state['serving_team'] = None
    emit('update_state', game_state, broadcast=True)

@socketio.on('start_game')
def handle_start_game(data):
    team = data['team']
    game_state['serving_team'] = team
    game_state['serve_streak'] = 1 # First serve counts as 1 on the streak
    
    # Start timer if not running
    if not game_state['timer_running']:
        now = time.time()
        game_state['timer_end_timestamp'] = now + game_state['timer_duration']
        game_state['timer_running'] = True
        
    emit('update_state', game_state, broadcast=True)

@socketio.on('update_score')
def handle_score(data):
    team = data['team']
    change = data['change']
    
    if change > 0:
        # User Requirement: "plus button should always add a point no matter what"
        if team == 'A':
            game_state['team_a_score'] += 1
        else:
            game_state['team_b_score'] += 1
            
        # Streak Logic based on Scoring Mode
        if game_state['scoring_mode'] == 'rally':
            # Rally: Point awarded on every serve
            if game_state['serving_team'] == team:
                # Serving team won the point -> Streak continues
                game_state['serve_streak'] += 1
            else:
                # Side-out: They get the point (already added above), become server
                game_state['serving_team'] = team
                # User correction: "in rally scoring they should start the serve streak when they get the point"
                game_state['serve_streak'] = 1 
                
        elif game_state['scoring_mode'] == 'traditional':
            # Traditional: "I only push the plus button when they get a point"
            # If serving team scores -> they keep serve, streak +1
            if game_state['serving_team'] == team:
                game_state['serve_streak'] += 1
            else:
                # Receiving team won rally -> Side-out logic handled by user manually (no button click usually)
                # But IF they click +, we add point.
                # Logic: If receiving team scores, they become server.
                game_state['serving_team'] = team
                # User correction: "in traditional mode the first point after they recieve the ball shoud add 2"
                game_state['serve_streak'] = 2 

        # Check for rotation (streakMs > limit)
        if game_state['serve_streak_limit'] > 0 and game_state['serve_streak'] > game_state['serve_streak_limit']:
            game_state['serve_streak'] = 1
            # Maintain same serving team, just reset streak (player rotation simulation)

    elif change < 0:
        # Decrement
        if team == 'A':
            game_state['team_a_score'] -= 1
        else:
            game_state['team_b_score'] -= 1
            
    # Prevent negative scores
    game_state['team_a_score'] = max(0, game_state['team_a_score'])
    game_state['team_b_score'] = max(0, game_state['team_b_score'])
    
    emit('update_state', game_state, broadcast=True)

@socketio.on('control_timer')
def handle_timer(data):
    action = data['action']
    
    if action == 'start':
        if not game_state['timer_running']:
            # Set the end time relative to now
            now = time.time()
            game_state['timer_end_timestamp'] = now + game_state['timer_duration']
            game_state['timer_running'] = True
    elif action == 'reset':
        game_state['timer_running'] = False
        game_state['timer_end_timestamp'] = None
    
    emit('update_state', game_state, broadcast=True)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5005)