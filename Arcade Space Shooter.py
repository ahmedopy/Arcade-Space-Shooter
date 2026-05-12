from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import math
import random  
import time

WINDOW_W = 1000
WINDOW_H = 650


# Camera variables 
camera_angle = 0
camera_offset_x = 0.0  
camera_offset_y = -8.0  
camera_offset_z = 18.0  
camera_height_speed = 1.0  
MIN_CAMERA_HEIGHT = 5.0   
MAX_CAMERA_HEIGHT = 20.0  
fovY = 90

ship_position = [0.0, 18.0, 8.0]  
ship_r = 180
x_r = 0
y_r = 0
z_r = 1
quadric = None 

ship_tilt_angle = 0.0  
tilt_speed = 10.0      
max_tilt = 30.0        

# Screen 
screen_tilt_angle = 0.0
target_screen_tilt = 0.0
TILT_SMOOTHNESS = 0.25
MAX_SCREEN_TILT = 8.0

# REMOVED BOUNDARIES 
X_MIN = -500.0  
X_MAX = 500.0  
Y_MIN = -500.0
Y_MAX = 500.0
Z_MIN = -40.0
Z_MAX = 40.0

SHIP_RADIUS = 2.0 
ASTEROID_BOUNCE_FORCE = 0.8      
shake_intensity = 0.0           
collision_cooldown = 0           

# Motion blur
ship_speed = 0.0
motion_blur_amount = 0.0
MAX_SPEED = 5.0

fpp = False  
asteroids = []
num_asteroids = 1000 
score = 0
enemy_health = 100

#zihan global

#ENEMY + BOSS 
player_pos = [0, 0, 60]   
enemy_bullets = []        
enemies = []              
boss = None           
ENEMY_SPEED = 2.0
BULLET_SPEED = 8.0
BOSS_SPEED = 1.2
rand_var = 423
player_bullets = [] 
BULLET_LIFESPAN = 100
mission_type = 1  
mission_target_kills = 10
mission_current_kills = 0
mission_start_time = time.time()
mission_duration = 120  
mission_completed = False

# Player 
player_max_health = 100
player_health = player_max_health
player_lives = 3
is_invincible = False
invincibility_timer = 0.0
respawn_timer = 0.0
HIT_INVINCIBILITY = 1.0
RESPAWN_DELAY = 1.5
RESPAWN_INVINCIBILITY = 2.5
GAME_STATE_PLAYING = "PLAYING"
GAME_STATE_GAME_OVER = "GAME_OVER"
game_state = GAME_STATE_PLAYING

last_frame_time = time.time()

# Feedback 
damage_flash_timer = 0.0
powerup_flash_timer = 0.0
feedback_text = ""
feedback_timer = 0.0

# Power-ups 
power_ups = []
active_effect_timers = {}
current_effects = set()
POWER_UP_TYPES = ["SHIELD", "SPEED_BOOST", "SLOW_MOTION"]
POWER_UP_SPAWN_CHANCE = 0.18
POWER_UP_WORLD_LIFETIME = 14.0
POWER_UP_RADIUS = 3.5
speed_boost_multiplier = 1.0
time_dilation_multiplier = 1.0
hazard_speed_penalty = 1.0
hazard_time_penalty = 1.0


#zihan update
for i in range(num_asteroids):
    r = random.uniform(0.3, 0.8)
    g = random.uniform(0.2, 0.7)
    b = random.uniform(0.1, 0.6)
    asteroids.append([
        random.uniform(X_MIN, X_MAX),   
        random.uniform(Y_MIN, Y_MAX),    
        random.uniform(Z_MIN, Z_MAX),   
        random.uniform(0.5, 3.0),       
        random.uniform(0, 360),         
        random.uniform(0.3, 3.0),       
        100                             
    ])


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 650)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def setupCamera():
    global fovY, fpp, shake_intensity, screen_tilt_angle
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.5384615, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if not fpp:
        # Third person 
        x = ship_position[0] + camera_offset_x
        y = ship_position[1] + camera_offset_y
        z = ship_position[2] + camera_offset_z
        
        # look at ship
        d = ship_position[0]
        e = ship_position[1]
        f = ship_position[2]
    else:
        # First person view 
        rad = math.radians(ship_r - 90)
        x = ship_position[0] + 0.5 * math.cos(rad)
        y = ship_position[1] + 0.5 * math.sin(rad)
        z = ship_position[2] + 1.5
        d = ship_position[0] + 100 * math.cos(rad)
        e = ship_position[1] + 100 * math.sin(rad)
        f = ship_position[2] + 0.5

    # Screen shake
    if shake_intensity > 0.1:
        shake_x = random.uniform(-shake_intensity, shake_intensity) * 0.05
        shake_y = random.uniform(-shake_intensity, shake_intensity) * 0.05
        shake_z = random.uniform(-shake_intensity, shake_intensity) * 0.03
        x += shake_x
        y += shake_y
        z += shake_z
        d += shake_x * 0.5
        e += shake_y * 0.5
        f += shake_z * 0.5

    glRotatef(screen_tilt_angle, 0, 0, 1)
    gluLookAt(x, y, z, d, e, f, 0, 0, 1)


def check_boundaries():
    if ship_position[0] - SHIP_RADIUS < X_MIN:
        ship_position[0] = X_MIN + SHIP_RADIUS
    elif ship_position[0] + SHIP_RADIUS > X_MAX:
        ship_position[0] = X_MAX - SHIP_RADIUS
    if ship_position[1] - SHIP_RADIUS < Y_MIN:
        ship_position[1] = Y_MIN + SHIP_RADIUS
    elif ship_position[1] + SHIP_RADIUS > Y_MAX:
        ship_position[1] = Y_MAX - SHIP_RADIUS
    if ship_position[2] - SHIP_RADIUS < Z_MIN:
        ship_position[2] = Z_MIN + SHIP_RADIUS
    elif ship_position[2] + SHIP_RADIUS > Z_MAX:
        ship_position[2] = Z_MAX - SHIP_RADIUS


def reset_ship_position():
    global ship_speed, motion_blur_amount, shake_intensity, collision_cooldown
    ship_position[0], ship_position[1], ship_position[2] = 0.0, 18.0, 8.0
    ship_speed = 0.0
    motion_blur_amount = 0.0
    shake_intensity = 0.0
    collision_cooldown = 0


def start_invincibility(duration):
    global is_invincible, invincibility_timer
    is_invincible = True
    invincibility_timer = max(invincibility_timer, duration)


def handle_death():
    global player_lives, game_state, respawn_timer, player_health, is_invincible, invincibility_timer
    player_lives = max(0, player_lives - 1)
    player_health = 0
    if player_lives <= 0:
        is_invincible = False
        invincibility_timer = 0.0
        game_state = GAME_STATE_GAME_OVER
        return
    respawn_timer = RESPAWN_DELAY
    start_invincibility(RESPAWN_DELAY + RESPAWN_INVINCIBILITY)
    reset_ship_position()


def complete_respawn():
    global player_health
    player_health = player_max_health
    start_invincibility(RESPAWN_INVINCIBILITY)


def restart_game_state():
    global player_health, player_lives, mission_current_kills, score, enemy_health
    global mission_completed, is_invincible, invincibility_timer, mission_start_time
    global respawn_timer, game_state, shake_intensity
    global speed_boost_multiplier, time_dilation_multiplier
    global hazard_speed_penalty, hazard_time_penalty
    global damage_flash_timer, powerup_flash_timer, feedback_text, feedback_timer

    player_health = player_max_health
    player_lives = 3
    mission_current_kills = 0
    mission_completed = False
    is_invincible = False
    invincibility_timer = 0.0
    respawn_timer = 0.0
    shake_intensity = 0.0
    mission_start_time = time.time()
    damage_flash_timer = 0.0
    powerup_flash_timer = 0.0
    feedback_text = ""
    feedback_timer = 0.0
    score = 0
    enemy_health = 100
    power_ups.clear()
    active_effect_timers.clear()
    current_effects.clear()
    speed_boost_multiplier = 1.0
    time_dilation_multiplier = 1.0
    hazard_speed_penalty = 1.0
    hazard_time_penalty = 1.0
    init_hazards()
    reset_ship_position()
    game_state = GAME_STATE_PLAYING


def apply_damage(amount, source="generic"):
    global player_health, shake_intensity, damage_flash_timer, feedback_text, feedback_timer

    if game_state != GAME_STATE_PLAYING:
        return
    if is_invincible or respawn_timer > 0:
        return

    player_health = max(0, player_health - amount)
    shake_intensity = max(shake_intensity, min(12.0, amount * 0.35))
    damage_flash_timer = 0.4
    feedback_text = "HIT!"
    feedback_timer = 0.8

    if player_health <= 0:
        handle_death()
    else:
        start_invincibility(HIT_INVINCIBILITY)


def update_survivability_timers(dt):
    global invincibility_timer, is_invincible, respawn_timer

    if invincibility_timer > 0:
        invincibility_timer = max(0.0, invincibility_timer - dt)
        if invincibility_timer <= 0:
            invincibility_timer = 0.0
            is_invincible = False

    if respawn_timer > 0:
        respawn_timer = max(0.0, respawn_timer - dt)
        if respawn_timer <= 0 and game_state == GAME_STATE_PLAYING:
            respawn_timer = 0.0
            complete_respawn()


def update_feedback_timers(dt):
    global damage_flash_timer, powerup_flash_timer, feedback_timer, feedback_text
    if damage_flash_timer > 0:
        damage_flash_timer = max(0.0, damage_flash_timer - dt)
    if powerup_flash_timer > 0:
        powerup_flash_timer = max(0.0, powerup_flash_timer - dt)
    if feedback_timer > 0:
        feedback_timer = max(0.0, feedback_timer - dt)
        if feedback_timer == 0:
            feedback_text = ""


def get_player_speed_scale():
    return speed_boost_multiplier * hazard_speed_penalty


def get_world_time_scale():
    return time_dilation_multiplier * hazard_time_penalty


def spawn_power_up(spawn_pos, forced_type=None):
    pu_type = forced_type if forced_type else random.choice(POWER_UP_TYPES)
    duration = 6.0 if pu_type == "SHIELD" else 8.0

    power_ups.append({
        "type": pu_type,
        "position": [spawn_pos[0], spawn_pos[1], spawn_pos[2]],
        "radius": POWER_UP_RADIUS,
        "active": True,
        "duration": duration,
        "remainingTime": POWER_UP_WORLD_LIFETIME
    })


def maybe_spawn_power_up(spawn_pos):
    if rng01() < POWER_UP_SPAWN_CHANCE:
        spawn_power_up(spawn_pos)


def activate_power_up(pu):
    global speed_boost_multiplier, time_dilation_multiplier, powerup_flash_timer, feedback_text, feedback_timer

    effect_type = pu["type"]
    duration = pu["duration"]

    active_effect_timers[effect_type] = max(active_effect_timers.get(effect_type, 0.0), duration)
    current_effects.add(effect_type)
    powerup_flash_timer = 0.5
    feedback_text = f"{effect_type.replace('_', ' ').title()}!"
    feedback_timer = 1.2

    if effect_type == "SHIELD":
        start_invincibility(duration)
    elif effect_type == "SPEED_BOOST":
        speed_boost_multiplier = 1.6
    elif effect_type == "SLOW_MOTION":
        time_dilation_multiplier = 0.55


def expire_effect(effect_type):
    global speed_boost_multiplier, time_dilation_multiplier
    active_effect_timers.pop(effect_type, None)
    current_effects.discard(effect_type)

    if effect_type == "SPEED_BOOST":
        speed_boost_multiplier = 1.0
    elif effect_type == "SLOW_MOTION":
        time_dilation_multiplier = 1.0


def update_power_ups(dt):
    global power_ups

    alive_pickups = []
    for pu in power_ups:
        pu["remainingTime"] -= dt
        if pu["remainingTime"] <= 0:
            continue

        px, py, pz = pu["position"]
        dist = math.sqrt(
            (ship_position[0] - px) ** 2 +
            (ship_position[1] - py) ** 2 +
            (ship_position[2] - pz) ** 2
        )

        if dist < SHIP_RADIUS + pu["radius"]:
            activate_power_up(pu)
            continue

        alive_pickups.append(pu)

    power_ups = alive_pickups

    expired = []
    for eff, remaining in list(active_effect_timers.items()):
        remaining -= dt
        active_effect_timers[eff] = remaining
        if remaining <= 0:
            expired.append(eff)

    for eff in expired:
        expire_effect(eff)


def draw_power_ups():
    for pu in power_ups:
        px, py, pz = pu["position"]
        glPushMatrix()
        glTranslatef(px, py, pz)
        if pu["type"] == "SHIELD":
            glColor3f(0.1, 0.8, 1.0)
        elif pu["type"] == "SPEED_BOOST":
            glColor3f(0.9, 0.9, 0.2)
        else:
            glColor3f(1.0, 0.4, 1.0)


        glutSolidCube(2.0) 
        glPopMatrix()


hazards = []


def init_hazards():
    hazards.clear()
    hazards.extend([
        {
            "type": "DEBRIS_FIELD",
            "center": [-150.0, 120.0, 6.0],
            "radius": 35.0,
            "active": False,
            "activationInterval": 16.0,
            "activeDuration": 7.5,
            "cooldownRemaining": 4.0,
            "activeTimeRemaining": 0.0,
            "effectStrength": 8.0,
            "pending_damage": 0.0
        },
        {
            "type": "SOLAR_FLARE",
            "center": [180.0, -120.0, 4.0],
            "radius": 30.0,
            "active": False,
            "activationInterval": 14.0,
            "activeDuration": 6.5,
            "cooldownRemaining": 6.0,
            "activeTimeRemaining": 0.0,
            "effectStrength": 0.6
        },
        {
            "type": "GRAVITY_DISTORTION",
            "center": [-220.0, -180.0, 5.0],
            "radius": 42.0,
            "active": False,
            "activationInterval": 18.0,
            "activeDuration": 8.0,
            "cooldownRemaining": 8.0,
            "activeTimeRemaining": 0.0,
            "effectStrength": 4.0
        }
    ])


def apply_hazard_effect(hazard, dt):
    global hazard_speed_penalty, hazard_time_penalty
    hx, hy, hz = hazard["center"]
    dist = math.sqrt(
        (ship_position[0] - hx) ** 2 +
        (ship_position[1] - hy) ** 2 +
        (ship_position[2] - hz) ** 2
    )

    if dist > hazard["radius"] or game_state != GAME_STATE_PLAYING:
        return

    htype = hazard["type"]
    if htype == "DEBRIS_FIELD":
        hazard["pending_damage"] = hazard.get("pending_damage", 0.0) + hazard["effectStrength"] * dt
        if hazard["pending_damage"] >= 1.0:
            dmg = int(hazard["pending_damage"])
            apply_damage(dmg, source="debris_field")
            hazard["pending_damage"] -= dmg
    elif htype == "SOLAR_FLARE":
        hazard_speed_penalty = min(hazard_speed_penalty, 0.55)
    elif htype == "GRAVITY_DISTORTION":
        if dist > 1e-6:
            drift = hazard["effectStrength"] * dt
            nx, ny, nz = (ship_position[0] - hx) / dist, (ship_position[1] - hy) / dist, (ship_position[2] - hz) / dist
            ship_position[0] += nx * drift
            ship_position[1] += ny * drift
            ship_position[2] += nz * drift
            hazard_time_penalty = min(hazard_time_penalty, 0.75)


def update_hazards(dt):
    global hazard_speed_penalty, hazard_time_penalty

    hazard_speed_penalty = 1.0
    hazard_time_penalty = 1.0
    hazard_dt = dt * time_dilation_multiplier

    for hazard in hazards:
        if hazard["active"]:
            hazard["activeTimeRemaining"] -= hazard_dt
            if hazard["activeTimeRemaining"] <= 0:
                hazard["active"] = False
                hazard["cooldownRemaining"] = hazard["activationInterval"]
            else:
                apply_hazard_effect(hazard, hazard_dt)
        else:
            hazard["cooldownRemaining"] -= hazard_dt
            if hazard["cooldownRemaining"] <= 0:
                hazard["active"] = True
                hazard["activeTimeRemaining"] = hazard["activeDuration"]


def draw_hazards():
    quad = gluNewQuadric() 

    for hazard in hazards:
        hx, hy, hz = hazard["center"]
        glPushMatrix()
        glTranslatef(hx, hy, hz)
        scale = hazard["radius"] / 10.0
        glScalef(scale, scale, scale)

        if hazard["type"] == "DEBRIS_FIELD":
            if hazard["active"]:
                glColor3f(0.7, 0.3, 0.3) 
            else:
                glColor3f(0.3, 0.2, 0.2) 
            
            glRotatef(30, 0, 1, 1) 
            glutSolidCube(10) 

        elif hazard["type"] == "SOLAR_FLARE":
            glColor3f(1.0, 0.6, 0.2)
            glRotatef(-90, 1, 0, 0) 
            gluCylinder(quad, 5, 0, 20, 10, 10) 

        else:
            glColor3f(0.4, 0.6, 1.0) 
            glScalef(2, 2, 0.2)
            glutSolidCube(10)

        glPopMatrix()


def specialKeyListener(key, x, y):
    global ship_r, ship_speed, motion_blur_amount
    if game_state != GAME_STATE_PLAYING or respawn_timer > 0:
        return
    speed_scale = get_player_speed_scale()

    rad1 = math.radians(ship_r - 90)

    if key == GLUT_KEY_UP:
        ship_position[0] += 0.8 * speed_scale * math.cos(rad1)  
        ship_position[1] += 0.8 * speed_scale * math.sin(rad1)
        
        # Increase speed when moving forward
        ship_speed = min(MAX_SPEED, ship_speed + 1.8 * speed_scale)
        motion_blur_amount = ship_speed / MAX_SPEED

    if key == GLUT_KEY_LEFT:
        ship_r += 5
    if key == GLUT_KEY_RIGHT:
        ship_r -= 5
    
    check_boundaries()



#zihan part

def draw_gun_small(x, y, z, rot_deg=0):
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(rot_deg, 0, 0, 1)

    # Body
    glColor3f(0.2, 0.2, 0.2)
    glPushMatrix()
    glScalef(1.0, 0.6, 0.4)
    glutSolidCube(40)
    glPopMatrix()

    # Barrel
    glColor3f(0.1, 0.1, 0.1)
    glPushMatrix()
    glTranslatef(25, 0, 0)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 5, 4, 40, 8, 8)
    glPopMatrix()

    # Tip
    glColor3f(0.8, 0.8, 0.2)
    glPushMatrix()
    glTranslatef(55, 0, 0)
    glutSolidCube(8)
    glPopMatrix()

    glPopMatrix()


def draw_gun_medium(x, y, z, rot_deg=0):
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(rot_deg, 0, 0, 1)

    # Body
    glColor3f(0.15, 0.15, 0.2)
    glPushMatrix()
    glScalef(1.4, 0.8, 0.5)
    glutSolidCube(45)
    glPopMatrix()

    # Top mount
    glColor3f(0.25, 0.25, 0.25)
    glPushMatrix()
    glTranslatef(0, 0, 18)
    glScalef(0.9, 0.6, 0.4)
    glutSolidCube(35)
    glPopMatrix()

    # Barrel
    glColor3f(0.05, 0.05, 0.05)
    glPushMatrix()
    glTranslatef(35, 0, 0)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 7, 6, 55, 10, 10)
    glPopMatrix()

    # Side stabilizer
    glColor3f(0.3, 0.3, 0.3)
    glPushMatrix()
    glTranslatef(-20, 18, 0)
    glScalef(0.6, 0.25, 0.25)
    glutSolidCube(40)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-20, -18, 0)
    glScalef(0.6, 0.25, 0.25)
    glutSolidCube(40)
    glPopMatrix()

    glPopMatrix()


def draw_gun_large(x, y, z, rot_deg=0):
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(rot_deg, 0, 0, 1)

    # Main heavy base
    glColor3f(0.12, 0.12, 0.12)
    glPushMatrix()
    glScalef(2.0, 1.1, 0.7)
    glutSolidCube(55)
    glPopMatrix()

    # Core block
    glColor3f(0.2, 0.2, 0.25)
    glPushMatrix()
    glTranslatef(0, 0, 22)
    glScalef(1.2, 0.8, 0.6)
    glutSolidCube(45)
    glPopMatrix()

    # Thick barrel
    glColor3f(0.05, 0.05, 0.05)
    glPushMatrix()
    glTranslatef(55, 0, 0)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 12, 10, 80, 12, 12)
    glPopMatrix()

    # Muzzle block
    glColor3f(0.8, 0.3, 0.1)
    glPushMatrix()
    glTranslatef(95, 0, 0)
    glScalef(0.6, 0.6, 0.6)
    glutSolidCube(25)
    glPopMatrix()

    # Side armor plates
    glColor3f(0.25, 0.25, 0.25)
    glPushMatrix()
    glTranslatef(10, 28, 0)
    glScalef(1.2, 0.25, 0.35)
    glutSolidCube(45)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(10, -28, 0)
    glScalef(1.2, 0.25, 0.35)
    glutSolidCube(45)
    glPopMatrix()

    glPopMatrix()

def draw_large_asteroid(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)

    glColor3f(0.6, 0.6, 0.6)  

    # Base shape
    glPushMatrix()
    glScalef(2.0, 1.6, 1.4)
    glutSolidCube(80)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(40, 20, 30)
    gluSphere(gluNewQuadric(), 30, 8, 8)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-30, -25, 10)
    gluSphere(gluNewQuadric(), 25, 8, 8)
    glPopMatrix()

    glPopMatrix()

def draw_medium_asteroid(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)

    glColor3f(0.7, 0.7, 0.7)

    glPushMatrix()
    glScalef(1.3, 1.2, 1.1)
    glutSolidCube(50)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(20, 15, 10)
    gluSphere(gluNewQuadric(), 18, 8, 8)
    glPopMatrix()
    glPopMatrix()

def draw_small_asteroid(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    glColor3f(0.75, 0.75, 0.75)
    # Core rock
    glPushMatrix()
    glScalef(0.9, 0.8, 0.7)
    glutSolidCube(35)
    glPopMatrix()
    # Small bump
    glPushMatrix()
    glTranslatef(12, 8, 6)
    gluSphere(gluNewQuadric(), 12, 8, 8)
    glPopMatrix()
    glPopMatrix()

#zihan update
def draw_enemy_asteroid(ast):
    x, y, z = ast[0], ast[1], ast[2]
    hp = ast[6]

    if hp > 70:
        draw_large_asteroid(x, y, z)
    elif hp >= 30:
        draw_medium_asteroid(x, y, z)
    else:
        draw_small_asteroid(x, y, z)

def draw_enemy(e):
    ex, ey, ez = e["pos"]

    glPushMatrix()
    glTranslatef(ex, ey, ez)

    # body
    glColor3f(0.9, 0.2, 0.2)
    glPushMatrix()
    glScalef(1.2, 1.0, 0.8)
    glutSolidCube(50)
    glPopMatrix()

    # head bump
    glColor3f(0.2, 0.2, 0.2)
    glPushMatrix()
    glTranslatef(0, 0, 30)
    gluSphere(gluNewQuadric(), 14, 8, 8)
    glPopMatrix()

    # cannon
    glColor3f(0.1, 0.1, 0.1)
    glPushMatrix()
    glTranslatef(25, 0, 0)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 8, 5, 40, 8, 8)
    glPopMatrix()

    glPopMatrix()


def draw_boss():
    global boss
    if boss is None:
        return

    bx, by, bz = boss["pos"]

    glPushMatrix()
    glTranslatef(bx, by, bz)

    # big body
    glColor3f(0.2, 0.2, 0.9)
    glPushMatrix()
    glScalef(2.5, 2.0, 1.2)
    glutSolidCube(80)
    glPopMatrix()

    # core sphere
    glColor3f(0.9, 0.9, 0.2)
    glPushMatrix()
    glTranslatef(0, 0, 60)
    gluSphere(gluNewQuadric(), 30, 10, 10)
    glPopMatrix()

    # 2 side cannons
    glColor3f(0.1, 0.1, 0.1)
    glPushMatrix()
    glTranslatef(90, 40, 0)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 12, 8, 60, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(90, -40, 0)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 12, 8, 60, 10, 10)
    glPopMatrix()

    glPopMatrix()



def rng01():
    global rand_var 
    rand_var = (rand_var * 1103515245 + 12345) % (2**31)
    return rand_var / float(2**31)   

def spawn_enemy(x, y, z=60):
    enemies.append({
        "pos": [x, y, z],
        "hp": 30,
        "shoot_cd": 60 + int(rng01()*90),  
        "shoot_timer": 30 + int(rng01()*60)
    })

def spawn_boss(x, y, z=90):
    global boss
    boss = {
        "pos": [x, y, z],
        "hp": 250,
        "shoot_cd": 25,
        "shoot_timer": 60,
        "phase": 0
    }

def update_asteroid_enemy_ai():
    px, py, pz = ship_position
    world_scale = get_world_time_scale()

    BASE_SPEED = 0.13   
    Z_FACTOR   = 0.18   

    for idx in enemy_asteroid_indices:
        ast = asteroids[idx]
        ax, ay, az, size, rot, rot_speed, hp = ast[:7]
        if hp <= 0:
            continue

        dx = px - ax
        dy = py - ay
        dz = pz - az
        mag = (dx*dx + dy*dy + dz*dz) ** 0.5
        if mag > 1e-6:
            dx /= mag
            dy /= mag
            dz /= mag

            ast[0] += dx * BASE_SPEED * world_scale
            ast[1] += dy * BASE_SPEED * world_scale
            ast[2] += dz * (BASE_SPEED * Z_FACTOR * world_scale)

        if len(ast) < 9:
            ast.append(120 + int(rng01() * 200))
            ast.append(90 + int(rng01() * 150))

        ast[8] -= world_scale
        if ast[8] <= 0:
            asteroid_enemy_fire(ast)
            ast[7] = 120 + int(rng01() * 300)
            ast[8] = ast[7]


def enemy_fire(e):

    px, py, pz = player_pos
    ex, ey, ez = e["pos"]

    dx = (px - ex) + (rng01() - 0.5) * 40
    dy = (py - ey) + (rng01() - 0.5) * 40
    dz = (pz - ez) + (rng01() - 0.5) * 10

    mag = (dx*dx + dy*dy + dz*dz) ** 0.5
    if mag == 0: 
        return
    dx, dy, dz = dx/mag, dy/mag, dz/mag
    enemy_bullets.append([ex, ey, ez, dx, dy, dz, BULLET_SPEED])


def update_enemies():
    px, py, pz = player_pos
    world_scale = get_world_time_scale()
    for e in enemies:
        ex, ey, ez = e["pos"]
        dx = px - ex
        dy = py - ey
        dz = pz - ez

        mag = (dx*dx + dy*dy + dz*dz) ** 0.5
        if mag != 0:
            dx, dy, dz = dx/mag, dy/mag, dz/mag
            e["pos"][0] += dx * ENEMY_SPEED * world_scale
            e["pos"][1] += dy * ENEMY_SPEED * world_scale
            e["pos"][2] += dz * (ENEMY_SPEED * 0.3 * world_scale)  

        # shoot timer
        e["shoot_timer"] -= world_scale
        if e["shoot_timer"] <= 0:
            enemy_fire(e)
            e["shoot_timer"] = e["shoot_cd"] + int(rng01()*60) 

def boss_fire():
    global boss
    if boss is None:
        return

    bx, by, bz = boss["pos"]
    px, py, pz = player_pos

    # boss burst fire
    for i in range(3):
        dx = (px - bx) + (rng01() - 0.5) * 80
        dy = (py - by) + (rng01() - 0.5) * 80
        dz = (pz - bz) + (rng01() - 0.5) * 20

        mag = (dx*dx + dy*dy + dz*dz) ** 0.5
        if mag == 0:
            continue
        dx, dy, dz = dx/mag, dy/mag, dz/mag
        enemy_bullets.append([bx, by, bz, dx, dy, dz, BULLET_SPEED + 3])


def update_boss():
    global boss
    if boss is None:
        return

    world_scale = get_world_time_scale()

    px, py, pz = player_pos
    bx, by, bz = boss["pos"]

    dx = px - bx
    dy = py - by
    dz = pz - bz
    mag = (dx*dx + dy*dy + dz*dz) ** 0.5
    if mag != 0:
        dx, dy, dz = dx/mag, dy/mag, dz/mag
        boss["pos"][0] += dx * BOSS_SPEED * world_scale
        boss["pos"][1] += dy * BOSS_SPEED * world_scale
        boss["pos"][2] += dz * (BOSS_SPEED * 0.25 * world_scale)

    # Shooting pattern
    boss["shoot_timer"] -= world_scale
    if boss["shoot_timer"] <= 0:
        boss_fire()
        if boss["hp"] > 120:
            boss["shoot_timer"] = 70
        else:
            boss["shoot_timer"] = 40

def update_enemy_bullets():
    world_scale = get_world_time_scale()
    alive = []
    for b in enemy_bullets:
        x, y, z, dx, dy, dz, sp = b
        x += dx * sp * world_scale
        y += dy * sp * world_scale
        z += dz * sp * world_scale

        dist_to_player = math.sqrt(
            (x - ship_position[0])**2 +
            (y - ship_position[1])**2 +
            (z - ship_position[2])**2
        )

        if dist_to_player < SHIP_RADIUS + 0.6:
            apply_damage(15, source="enemy_bullet")
            continue
        if -1200 < x < 1200 and -1200 < y < 1200 and -200 < z < 1200:
            alive.append([x, y, z, dx, dy, dz, sp])

    enemy_bullets[:] = alive

def fire_laser():
    global player_bullets
    rad = math.radians(ship_r - 90)
    dx = math.cos(rad)
    dy = math.sin(rad)
    new_bullet = [ship_position[0], ship_position[1], ship_position[2], dx, dy, 0, 100]
    player_bullets.append(new_bullet)

def update_player_bullets():
    global player_bullets, score, enemy_health, mission_current_kills
    alive_bullets = []
    

    if score >= 250:
        bullet_damage = 100 
        current_bullet_color = (1, 0, 0) 
    elif score >= 100:
        bullet_damage = 50   
        current_bullet_color = (1, 1, 0) 
    else:
        bullet_damage = 25  
        current_bullet_color = (0, 1, 1)

    for b in player_bullets:
        b[0] += b[3] * 5.0 
        b[1] += b[4] * 5.0
        b[6] -= 1 
        
        hit_asteroid = False
        for ast in asteroids:
            if ast[6] <= 0: 
                continue 
            ax, ay, az, asize = ast[0], ast[1], ast[2], ast[3]
            dist = math.sqrt((b[0]-ax)**2 + (b[1]-ay)**2 + (b[2]-az)**2)

            if dist < asize + 1.5:
                ast[6] -= bullet_damage 
                enemy_health = max(0, ast[6]) 
                hit_asteroid = True
                if ast[6] <= 0:
                    score += 20              
                    mission_current_kills += 1 
                    maybe_spawn_power_up((ax, ay, az))
                    ast[0] = random.uniform(X_MIN, X_MAX)
                    ast[1] = random.uniform(Y_MIN, Y_MAX)
                    ast[2] = random.uniform(Z_MIN, Z_MAX)
                    ast[6] = 100 
                break

        if not hit_asteroid and b[6] > 0:
            if len(b) < 8: b.append(current_bullet_color)
            else: b[7] = current_bullet_color
            alive_bullets.append(b)
    player_bullets[:] = alive_bullets

def update_missions():
    global mission_completed, mission_type, mission_current_kills
    elapsed_time = time.time() - mission_start_time
    remaining_time = max(0, mission_duration - elapsed_time)
    if mission_type == 1: 
        if mission_current_kills >= mission_target_kills:
            mission_completed = True
    elif mission_type == 2: 
        if remaining_time <= 0:
            mission_completed = True

def increment_mission_kills():
    global mission_current_kills
    mission_current_kills += 1

def draw_mission_status():
    elapsed_time = time.time() - mission_start_time
    remaining_time = int(max(0, mission_duration - elapsed_time))
    if mission_completed:
        draw_text(400, 325, "MISSION ACCOMPLISHED!", GLUT_BITMAP_TIMES_ROMAN_24)
        return
    if mission_type == 1:
        status_text = f"OBJECTIVE: Destroy Asteroids ({mission_current_kills}/{mission_target_kills})"
    else:
        status_text = f"OBJECTIVE: Survive! Time Left: {remaining_time}s"
    draw_text(20, 440, status_text)

#zihanpart end 


#zihan update

enemy_asteroid_indices = []
ENEMY_ASTEROID_COUNT = 12   

def init_asteroid_enemy_ai():
    global enemy_asteroid_indices
    enemy_asteroid_indices = list(range(len(asteroids)))
    random.shuffle(enemy_asteroid_indices)
    enemy_asteroid_indices = enemy_asteroid_indices[:min(ENEMY_ASTEROID_COUNT, len(asteroids))]
    for idx in enemy_asteroid_indices:
        ast = asteroids[idx]
        if len(ast) < 9:
            ast.append(120 + int(rng01() * 200))  
            ast.append(90 + int(rng01() * 150))   

def asteroid_enemy_fire(ast):
    ax, ay, az = ast[0], ast[1], ast[2]
    px, py, pz = ship_position
    dx = px - ax
    dy = py - ay
    dz = pz - az
    mag = (dx*dx + dy*dy + dz*dz) ** 0.5
    if mag == 0:
        return
    dx /= mag
    dy /= mag
    dz /= mag
    enemy_bullets.append([ax, ay, az, dx, dy, dz, BULLET_SPEED * 0.8]) 

#zihan update end







def keyboardListener(key, x, y):
    global ship_tilt_angle, fpp, ship_speed, motion_blur_amount, target_screen_tilt,  camera_offset_z
    
    if key == b'r':
        restart_game_state()
        reset_ship_position()
        return
    if game_state != GAME_STATE_PLAYING:
        return
    if respawn_timer > 0:
        return
    speed_scale = get_player_speed_scale()
    if key == b'n':
        ship_position[2] -= 0.5 * speed_scale 
    if key == b'm':
        ship_position[2] += 0.5 * speed_scale
    
    if key == b'a':
        ship_position[0] -= 1.2 * speed_scale
        if ship_tilt_angle < max_tilt:
            ship_tilt_angle += tilt_speed
            if ship_tilt_angle > max_tilt:
                ship_tilt_angle = max_tilt
        
        target_screen_tilt = MAX_SCREEN_TILT
    
    elif key == b'd':
        ship_position[0] += 1.2 * speed_scale
        if ship_tilt_angle > -max_tilt:
            ship_tilt_angle -= tilt_speed
            if ship_tilt_angle < -max_tilt:
                ship_tilt_angle = -max_tilt
        
        target_screen_tilt = -MAX_SCREEN_TILT
    
    if key == b'q':
        camera_offset_z = min(MAX_CAMERA_HEIGHT, camera_offset_z + camera_height_speed)
    
    if key == b'e':
        camera_offset_z = max(MIN_CAMERA_HEIGHT, camera_offset_z - camera_height_speed)
    
    if key == b'z':
        camera_offset_z = 18.0
    
    if key == b'c':
        fpp = not fpp
        
    if key == b' ': 
        fire_laser()

    check_boundaries()


def draw_ship():
    global quadric, ship_speed, motion_blur_amount
    global damage_flash_timer, powerup_flash_timer
    
    if motion_blur_amount > 0.3:
        speed_factor = (motion_blur_amount - 0.3) / 0.7  
        num_trails = int(speed_factor * 10) + 1  
        
        for i in range(num_trails):
            glPushMatrix()
            
            offset = (i + 1) * speed_factor * 0.5
            
            rad = math.radians(ship_r + 90)
            trail_x = ship_position[0] + offset * math.cos(rad)
            trail_y = ship_position[1] + offset * math.sin(rad)
            trail_z = ship_position[2]
            
            glTranslatef(trail_x, trail_y, trail_z)
            glRotatef(ship_r, x_r, y_r, z_r)
            glRotatef(ship_tilt_angle * 0.7, 0, 0, 1)
            
            trail_fade = 1.0 - (i / num_trails) * 0.9
            cyan_r = 0.3 * trail_fade
            cyan_g = 1.0 * trail_fade
            cyan_b = 1.0 * trail_fade
            
            glColor3f(cyan_r, cyan_g, cyan_b)
            glRotatef(90.0, 1.0, 0.0, 0.0)
            glRotatef(180.0, 1.0, 0.0, 0.0)
            if quadric is None:
                quadric = gluNewQuadric()
            
            glPushMatrix()
            glRotatef(180.0, 0.0, 1.0, 0.0)
            glTranslatef(0.0, 0.0, -1.2)
            trail_scale = 0.6 + trail_fade * 0.4
            gluCylinder(quadric, 
                       0.35 * trail_scale, 
                       0.20 * trail_scale, 
                       2.4 * trail_scale, 
                    12, 6)
            glPopMatrix()
            
            glPopMatrix()
    
    glPushMatrix()
    glTranslatef(ship_position[0], ship_position[1], ship_position[2])
    glRotatef(ship_r, x_r, y_r, z_r)
    glRotatef(ship_tilt_angle, 0, 0, 1)
    glRotatef(90.0, 1.0, 0.0, 0.0)
    glRotatef(180.0, 1.0, 0.0, 0.0)

    base_r, base_g, base_b = 0.70, 0.75, 0.85
    if damage_flash_timer > 0:
        base_r, base_g, base_b = 1.0, 0.45, 0.45
    elif powerup_flash_timer > 0:
        base_r, base_g, base_b = 0.55, 1.0, 0.65

    glColor3f(base_r, base_g, base_b)
    glPushMatrix()
    glRotatef(180.0, 0.0, 1.0, 0.0)
    glTranslatef(0.0, 0.0, -1.2)

    if quadric is None:
        quadric = gluNewQuadric()

    gluCylinder(quadric, 0.35, 0.20, 2.4, 18, 6)
    glPopMatrix()

    glColor3f(1, 1, 1)
    glPushMatrix()
    glTranslatef(0.0, 0.0, -1.45)
    gluSphere(quadric, 0.22, 18, 12)
    glPopMatrix()

    glColor3f(1, 1, 0)
    glPushMatrix()
    glTranslatef(0.0, 0.18, -0.25)
    gluSphere(quadric, 0.22, 18, 12)
    glPopMatrix()

    glColor3f(0.55, 0.58, 0.68)

    glPushMatrix()
    glTranslatef(-0.75, 0.0, 0.0)
    glRotatef(10.0, 0.0, 0.0, 1.0)
    glutSolidCube(0.55)
    glTranslatef(-0.35, 0.0, 0.10)
    glutSolidCube(0.45)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.75, 0.0, 0.0)
    glRotatef(-10.0, 0.0, 0.0, 1.0)
    glutSolidCube(0.55)
    glTranslatef(0.35, 0.0, 0.10)
    glutSolidCube(0.45)
    glPopMatrix()

    glColor3f(0.60, 0.62, 0.72)
    glPushMatrix()
    glTranslatef(0.0, 0.35, 0.90)
    glutSolidCube(0.30)
    glPopMatrix()

    glPopMatrix()


def draw_asteroid(x, y, z, size, rotation):
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(rotation, 0.3, 0.7, 0.2)
    glColor3f(0.4, 0.3, 0.2)
    glutSolidSphere(size, 10, 10)
    glPopMatrix()


#zihan update
def draw_all_asteroids():
    for i, ast in enumerate(asteroids):
        x, y, z, size, rot, rot_speed, hp = ast[:7]
        draw_asteroid(x, y, z, size, rot)
        asteroids[i][4] = (rot + rot_speed) % 360


#zihan updatewith opy
def check_asteroid_collisions():
    global ship_position, shake_intensity, collision_cooldown
    global motion_blur_amount, ship_speed, enemy_health

    if game_state != GAME_STATE_PLAYING:
        return False

    if collision_cooldown > 0:
        collision_cooldown -= 1
        return False

    collision_happened = False


    for ast in asteroids:
        if ast[6] <= 0: 
            continue 
        
        ast_x, ast_y, ast_z, ast_size, ast_rot, ast_speed, ast_hp = ast[:7]
        dx = ship_position[0] - ast_x
        dy = ship_position[1] - ast_y
        dz = ship_position[2] - ast_z

        distance = math.sqrt(dx*dx + dy*dy + dz*dz)
        min_distance = SHIP_RADIUS + ast_size

        if 0 < distance < min_distance:
            collision_happened = True
            collision_cooldown = 10

            norm_dx, norm_dy, norm_dz = dx/distance, dy/distance, dz/distance
            push_distance = (min_distance - distance) * ASTEROID_BOUNCE_FORCE

            ship_position[0] += norm_dx * push_distance
            ship_position[1] += norm_dy * push_distance
            ship_position[2] += norm_dz * push_distance

            shake_intensity = min(15.0, ast_size * 5.0)

            # Damage asteroid 
            ast[6] = max(0, ast[6] - 20)

            if not is_invincible and respawn_timer <= 0:
                apply_damage(25, source="asteroid_collision")
            
            # respawn
            if ast[6] <= 0:
                maybe_spawn_power_up((ast_x, ast_y, ast_z))
                ast[0], ast[1], ast[2] = random.uniform(X_MIN, X_MAX), random.uniform(Y_MIN, Y_MAX), random.uniform(Z_MIN, Z_MAX)
                ast[6] = 100
                enemy_health = 100
            break

    return collision_happened



def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 650)

    setupCamera()
    draw_all_asteroids()
    draw_hazards()
    draw_power_ups()
    draw_ship()

    #zihan
    for b in player_bullets:
        glPushMatrix()
        glTranslatef(b[0], b[1], b[2])
        glColor3f(0, 1, 1) 
        
        glutSolidCube(0.5) 
        glPopMatrix()
    draw_text(20, 620, f"Score: {score:02d}")
    draw_text(20, 590, f"Enemy Health: {enemy_health}")
    draw_text(20, 560, f"Health: {player_health}/{player_max_health}")
    draw_text(20, 530, f"Lives: {player_lives}")
    if is_invincible:
        draw_text(20, 500, f"Invincible: {invincibility_timer:.1f}s")
    effects_label = ", ".join(sorted(current_effects)) if current_effects else "None"
    draw_text(20, 470, f"Effects: {effects_label}")
    draw_mission_status()
    active_hazard_labels = [hz["type"] for hz in hazards if hz["active"]]
    hazard_text = ", ".join(active_hazard_labels) if active_hazard_labels else "None"
    draw_text(20, 410, f"Hazards Active: {hazard_text}")
    if feedback_text:
        draw_text(420, 600, feedback_text, GLUT_BITMAP_TIMES_ROMAN_24)

    for e in enemies:
        draw_enemy(e)
        draw_enemy_asteroid(e)

    draw_boss()


    draw_gun_small(0, 0, 40, rot_deg=0)
    draw_gun_medium(-200, 0, 40, rot_deg=30)
    draw_gun_large(200, 0, 40, rot_deg=-30)

    if game_state == GAME_STATE_GAME_OVER:
        draw_text(380, 340, "GAME OVER", GLUT_BITMAP_TIMES_ROMAN_24)
        draw_text(360, 310, "Press R to restart", GLUT_BITMAP_HELVETICA_18)
    glutSwapBuffers()


def idle():
    global ship_tilt_angle, shake_intensity, ship_speed, motion_blur_amount
    global screen_tilt_angle, target_screen_tilt, last_frame_time
    now = time.time()
    dt = now - last_frame_time
    last_frame_time = now
    dt = min(max(dt, 0.001), 0.2)
    player_pos[0], player_pos[1], player_pos[2] = ship_position
    update_survivability_timers(dt)
    update_power_ups(dt)
    update_hazards(dt)
    update_feedback_timers(dt)
    if game_state != GAME_STATE_PLAYING:
        glutPostRedisplay()
        return

    update_missions() 
    update_player_bullets()

    if abs(ship_tilt_angle) > 0.1:
        ship_tilt_angle *= 0.97
    else:
        ship_tilt_angle = 0.0

    tilt_difference = target_screen_tilt - screen_tilt_angle
    screen_tilt_angle += tilt_difference * TILT_SMOOTHNESS
    
    if abs(target_screen_tilt) > 0.1:
        target_screen_tilt *= 0.8
    else:
        target_screen_tilt = 0.0
    

    if ship_speed > 0:
        ship_speed *= 0.92
        if ship_speed < 0.1:
            ship_speed = 0.0
    
    motion_blur_amount = ship_speed / MAX_SPEED
    
    if check_asteroid_collisions():
        pass
    else:
        if shake_intensity > 0:
            shake_intensity *= 0.85

    # Zihan updates
    update_asteroid_enemy_ai()
    update_enemies()
    update_boss()
    update_enemy_bullets()
    glutPostRedisplay()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 650)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Arcade Space Shooter - Unlimited Flight")
    #zihan update
    init_asteroid_enemy_ai()
    init_hazards()

    # ---- Zihan ----
    # enemies are astroid, so no need spawn_enemy / spawn_boss
    # spawn_enemy(-300, 200, 80)
    # spawn_enemy(250, -150, 70)
    # spawn_enemy(-100, -250, 60)
    # spawn_boss(400, 400, 120)
    # -----------------------------------------

    glutDisplayFunc(showScreen)
    glutIdleFunc(idle)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)

    glutMainLoop()

if __name__ == "__main__":
    main()
