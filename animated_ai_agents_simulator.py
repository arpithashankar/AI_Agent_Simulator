import pygame
import sys
import random
from collections import deque

pygame.init()

CELL = 80
ROWS = 5
COLS = 8

WIDTH = COLS * CELL
HEIGHT = ROWS * CELL + 100

WHITE = (255,255,255)
BLACK = (0,0,0)
RED = (255,0,0)
GREEN = (0,200,0)
YELLOW = (255,255,0)
BLUE = (100,150,255)
GRAY = (200,200,200)

screen = pygame.display.set_mode((WIDTH,HEIGHT))
pygame.display.set_caption("AI Agent Types Demonstration")

font = pygame.font.SysFont("Arial",24)

# Environment
grid = [[0]*COLS for _ in range(ROWS)]

obstacles = [(0,3),(2,4),(3,2)]

for r,c in obstacles:
    grid[r][c] = 1

goal = [0,7]
agent = [0,0]

visited = set()

message = "Press 1:Reflex 2:Model 3:Goal 4:Utility"

# -----------------------
# Draw Utility Values
# -----------------------

def draw_utilities():

    for dx,dy in [(0,1),(1,0),(-1,0),(0,-1)]:

        nx = agent[0] + dx
        ny = agent[1] + dy

        if 0 <= nx < ROWS and 0 <= ny < COLS and grid[nx][ny] == 0:

            dist = abs(goal[0]-nx) + abs(goal[1]-ny)

            text = font.render(str(dist),True,BLACK)

            x = ny*CELL + CELL//3
            y = nx*CELL + CELL//3

            screen.blit(text,(x,y))

# -----------------------
# Draw Environment
# -----------------------

def draw():

    screen.fill(WHITE)

    for r in range(ROWS):
        for c in range(COLS):

            rect = pygame.Rect(c*CELL,r*CELL,CELL,CELL)

            if grid[r][c] == 1:
                pygame.draw.rect(screen,RED,rect)

            if (r,c) in visited:
                pygame.draw.rect(screen,GRAY,rect)

            pygame.draw.rect(screen,BLACK,rect,1)

    pygame.draw.rect(screen,YELLOW,(agent[1]*CELL,agent[0]*CELL,CELL,CELL))
    pygame.draw.rect(screen,GREEN,(goal[1]*CELL,goal[0]*CELL,CELL,CELL))

    text = font.render(message,True,BLUE)
    screen.blit(text,(20,ROWS*CELL+20))

    draw_utilities()

    pygame.display.update()

# -----------------------
# Move Agent
# -----------------------

def move(dx,dy):

    nx = agent[0] + dx
    ny = agent[1] + dy

    if 0 <= nx < ROWS and 0 <= ny < COLS:

        if grid[nx][ny] == 0:

            agent[0] = nx
            agent[1] = ny

# -----------------------
# Simple Reflex Agent
# -----------------------

def reflex():

    global message

    if agent[1]+1 < COLS and grid[agent[0]][agent[1]+1] == 0:

        message = "Reflex: Path clear → Move Right"
        move(0,1)

    else:

        message = "Reflex: Obstacle → Move Down"
        move(1,0)

# -----------------------
# Model Based Agent
# -----------------------

def model():

    global message

    visited.add((agent[0],agent[1]))

    message = "Model Agent: remembering visited cells"

    if agent[1]+1 < COLS and (agent[0],agent[1]+1) not in visited:
        move(0,1)
    else:
        move(1,0)

# -----------------------
# Goal Based Agent (BFS)
# -----------------------

def bfs_plan(start, goal):

    queue = deque([start])
    bfs_visited = set([start])
    parent = {}

    while queue:

        node = queue.popleft()

        if node == goal:
            break

        r,c = node

        moves = [(r+1,c),(r-1,c),(r,c+1),(r,c-1)]

        for nr,nc in moves:

            if 0<=nr<ROWS and 0<=nc<COLS:

                if grid[nr][nc]==0 and (nr,nc) not in bfs_visited:

                    bfs_visited.add((nr,nc))
                    parent[(nr,nc)] = node
                    queue.append((nr,nc))

    if goal not in parent:
        return []

    path = []
    cur = goal

    while cur != start:
        path.append(cur)
        cur = parent[cur]

    path.append(start)
    path.reverse()

    return path


def goal_agent():

    global message

    message = "Goal Agent: planning path using BFS"

    path = bfs_plan(tuple(agent),tuple(goal))

    for step in path[1:]:

        agent[0] = step[0]
        agent[1] = step[1]

        draw()
        pygame.time.delay(1000)

# -----------------------
# Utility Based Agent
# -----------------------

def utility():

    global message

    if agent == goal:
        message = "Utility Agent: Goal Reached!"
        return

    moves = [(0,1),(1,0),(-1,0),(0,-1)]

    best_moves = []
    best_score = float('inf')

    for dx,dy in moves:

        nx = agent[0] + dx
        ny = agent[1] + dy

        if 0 <= nx < ROWS and 0 <= ny < COLS and grid[nx][ny] == 0:

            dist = abs(goal[0]-nx) + abs(goal[1]-ny)

            if dist < best_score:
                best_score = dist
                best_moves = [(dx,dy)]

            elif dist == best_score:
                best_moves.append((dx,dy))

    if best_moves:

        move_choice = random.choice(best_moves)

        visited.add((agent[0],agent[1]))

        move(move_choice[0],move_choice[1])

        message = f"Utility Agent: best distance = {best_score}"

# -----------------------
# Reset
# -----------------------

def reset():

    global agent, visited

    agent = [0,0]
    visited = set()

# -----------------------
# Main Loop
# -----------------------

clock = pygame.time.Clock()

while True:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_1:

                reset()

                for i in range(12):

                    reflex()
                    draw()
                    pygame.time.delay(1000)

            if event.key == pygame.K_2:

                reset()

                for i in range(12):

                    model()
                    draw()
                    pygame.time.delay(1000)

            if event.key == pygame.K_3:

                reset()

                goal_agent()

            if event.key == pygame.K_4:

                reset()

                for i in range(20):

                    utility()
                    draw()
                    pygame.time.delay(1000)

                    if agent == goal:
                        break

    draw()

    clock.tick(60)