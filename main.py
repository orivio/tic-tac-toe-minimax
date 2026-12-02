import math
import sys
import pygame

# --- Game Constants ---
AI = 'O'
HUMAN = 'X'
EMPTY = ' '

# --- Pygame Visual Constants ---
WIDTH, HEIGHT = 600, 680
BOARD_SIZE = 600
SQUARE_SIZE = BOARD_SIZE // 3

BG_COLOR = (28, 28, 36)
GRID_COLOR = (65, 68, 82)
HOVER_COLOR = (40, 42, 54)
X_COLOR = (235, 87, 87)
O_COLOR = (86, 204, 242)
WIN_LINE_COLOR = (242, 201, 76)
TEXT_COLOR = (240, 240, 245)

LINE_WIDTH = 10
CIRCLE_RADIUS = SQUARE_SIZE // 3
CIRCLE_WIDTH = 14
CROSS_WIDTH = 18
SPACE = SQUARE_SIZE // 4

# ==========================================
# STUDENT LAB SECTION (Complete TODOs 1 - 5)
# ==========================================

def get_available_moves(board):
    # TODO 1: Return a list of all indices (0-8) where board[i] is EMPTY.
    # Example: [0, 2, 5, 8]
    toRet = []
    for i in range(0, 9):
        if board[i] == EMPTY:
            toRet.append(i)
    return toRet
        

def check_winner(board):
    win_conditions = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8), # Rows
        (0, 3, 6), (1, 4, 7), (2, 5, 8), # Columns
        (0, 4, 8), (2, 4, 6)             # Diagonals
    ]
    # TODO 2: Check every (a, b, c) tuple in win_conditions.
    # - If board[a] == board[b] == board[c] and board[a] != EMPTY:
    #     return board[a]  ('X' or 'O')
    # - If EMPTY is not in board:
    #     return 'Draw'
    # - Otherwise, return None (game is still going)
    for set in win_conditions:
        if board[set[0]] == board[set[1]] == board[set[2]] and board[set[0]] != EMPTY:
            return board[set[0]]
    if EMPTY not in board:
        return 'Draw'
    return None

def minimax(board, is_maximizing):
    # TODO 3: Base Case (Terminal State)
    # Call check_winner(board).
    # - If result == AI: return 1
    # - If result == HUMAN: return -1
    # - If result == 'Draw': return 0
    res = check_winner(board)
    if res == AI:
        return 1
    if res == HUMAN:
        return -1
    if res == 'Draw':
        return 0
    
    if is_maximizing:
        best_score = -math.inf
        # TODO 4: Maximizer's Turn (AI)
        # Loop through move in get_available_moves(board):
        #   1. board[move] = AI
        #   2. score = minimax(board, False)
        #   3. board[move] = EMPTY  <-- Don't forget to undo!
        #   4. best_score = max(best_score, score)
        for move in get_available_moves(board):
            board[move] = AI
            score = minimax(board, False)
            board[move] = EMPTY
            best_score = max(best_score, score)
        return best_score
    else:
        best_score = math.inf
        # TODO 5: Minimizer's Turn (HUMAN)
        # Loop through move in get_available_moves(board):
        #   1. board[move] = HUMAN
        #   2. score = minimax(board, True)
        #   3. board[move] = EMPTY  <-- Don't forget to undo!
        #   4. best_score = min(best_score, score)
        for move in get_available_moves(board):
            board[move] = HUMAN
            score = minimax(board, True)
            board[move] = EMPTY
            best_score = min(best_score, score)
        return best_score

def get_best_move(board):
    best_score = -math.inf
    best_move = None
    for move in get_available_moves(board):
        board[move] = AI
        score = minimax(board, False)
        board[move] = EMPTY
        if score > best_score:
            best_score = score
            best_move = move
    return best_move

# ==========================================
# PYGAME UI & GAME LOOP (Do Not Modify)
# ==========================================

def get_win_line_coords(board):
    win_conditions = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    ]
    for a, _, c in win_conditions:
        if board[a] == board[c] != EMPTY and board[a] == board[(a + c) // 2]:
            return (a, c)
    return None

def draw_board(screen, board, game_over):
    screen.fill(BG_COLOR)

    # Hover highlight
    if not game_over:
        mx, my = pygame.mouse.get_pos()
        if my < BOARD_SIZE:
            col, row = mx // SQUARE_SIZE, my // SQUARE_SIZE
            idx = row * 3 + col
            if 0 <= idx < 9 and board[idx] == EMPTY:
                rect = pygame.Rect(col * SQUARE_SIZE + 12, row * SQUARE_SIZE + 12, SQUARE_SIZE - 24, SQUARE_SIZE - 24)
                pygame.draw.rect(screen, HOVER_COLOR, rect, border_radius=12)

    # Grid lines
    for i in (1, 2):
        pygame.draw.line(screen, GRID_COLOR, (20, i * SQUARE_SIZE), (BOARD_SIZE - 20, i * SQUARE_SIZE), LINE_WIDTH)
        pygame.draw.line(screen, GRID_COLOR, (i * SQUARE_SIZE, 20), (i * SQUARE_SIZE, BOARD_SIZE - 20), LINE_WIDTH)

    # X and O pieces
    for i, mark in enumerate(board):
        row, col = i // 3, i % 3
        cx, cy = col * SQUARE_SIZE + SQUARE_SIZE // 2, row * SQUARE_SIZE + SQUARE_SIZE // 2
        if mark == 'O':
            pygame.draw.circle(screen, O_COLOR, (cx, cy), CIRCLE_RADIUS, CIRCLE_WIDTH)
        elif mark == 'X':
            pygame.draw.line(screen, X_COLOR, (col * SQUARE_SIZE + SPACE, row * SQUARE_SIZE + SPACE),
                             (col * SQUARE_SIZE + SQUARE_SIZE - SPACE, row * SQUARE_SIZE + SQUARE_SIZE - SPACE), CROSS_WIDTH)
            pygame.draw.line(screen, X_COLOR, (col * SQUARE_SIZE + SPACE, row * SQUARE_SIZE + SQUARE_SIZE - SPACE),
                             (col * SQUARE_SIZE + SQUARE_SIZE - SPACE, row * SQUARE_SIZE + SPACE), CROSS_WIDTH)

    # Winning strike-through line
    if game_over:
        line = get_win_line_coords(board)
        if line:
            start_idx, end_idx = line
            p1 = ((start_idx % 3) * SQUARE_SIZE + SQUARE_SIZE // 2, (start_idx // 3) * SQUARE_SIZE + SQUARE_SIZE // 2)
            p2 = ((end_idx % 3) * SQUARE_SIZE + SQUARE_SIZE // 2, (end_idx // 3) * SQUARE_SIZE + SQUARE_SIZE // 2)
            pygame.draw.line(screen, WIN_LINE_COLOR, p1, p2, 12)

def draw_status(screen, font, message):
    pygame.draw.rect(screen, (20, 20, 26), (0, BOARD_SIZE, WIDTH, HEIGHT - BOARD_SIZE))
    text = font.render(message, True, TEXT_COLOR)
    screen.blit(text, text.get_rect(center=(WIDTH // 2, BOARD_SIZE + (HEIGHT - BOARD_SIZE) // 2)))

def play_game():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tic-Tac-Toe Minimax Lab")
    font = pygame.font.SysFont("segoeui", 26, bold=True)
    clock = pygame.time.Clock()

    board = [EMPTY] * 9
    game_over = False
    status_msg = "Your Turn (X) - Click a square"

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                board = [EMPTY] * 9
                game_over = False
                status_msg = "Your Turn (X) - Click a square"

            if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                mx, my = event.pos
                if my < BOARD_SIZE:
                    move = (my // SQUARE_SIZE) * 3 + (mx // SQUARE_SIZE)
                    available = get_available_moves(board)

                    if available is not None and move in available:
                        board[move] = HUMAN
                        winner = check_winner(board)

                        if winner is not None:
                            game_over = True
                            status_msg = "It's a Draw! Press 'R' to restart" if winner == 'Draw' else f"{winner} Wins! Press 'R' to restart"
                        else:
                            draw_board(screen, board, game_over)
                            draw_status(screen, font, "AI is thinking...")
                            pygame.display.flip()

                            ai_move = get_best_move(board)
                            if ai_move is not None:
                                board[ai_move] = AI

                            winner = check_winner(board)
                            if winner is not None:
                                game_over = True
                                status_msg = "It's a Draw! Press 'R' to restart" if winner == 'Draw' else f"{winner} Wins! Press 'R' to restart"
                            else:
                                status_msg = "Your Turn (X) - Click a square"

        draw_board(screen, board, game_over)
        draw_status(screen, font, status_msg)
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    # Student Lab Checklist Step 1 Test:
    # print(check_winner(['X', 'X', 'X', ' ', ' ', ' ', ' ', ' ', ' ']))
    play_game()


