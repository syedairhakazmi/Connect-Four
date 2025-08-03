
# ================== Game Constants ==================
rows = 6
cols = 7
human = 'X'
AI = 'O'
empty_cell = '.'
max_depth = 6

# ================== Board Functions ==================
def create_board ():
    """Create an empty game board"""
    board = []
    for _ in range (rows):
        row = []
        for i in range (cols):
            row.append (empty_cell)
        board.append (row)
    return board

def print_board (board):
    """Print the current game board"""
    for row in board:
        print (' '.join (row))
    print ('1 2 3 4 5 6 7')

def is_valid (board, col):
    """Check if a move is valid in the given column"""
    return board [0] [col] == empty_cell

def get_next_row (board, col):
    """Get the next available row in the given column"""
    for r in reversed (range (rows)):
        if board [r] [col] == empty_cell:
            return r
    return None

def drop_piece (board, row, col, piece):
    """Place a game piece on the board"""
    board [row] [col] = piece

# ================== Game Logic Functions ==================
def winning_move (board, piece):
    """Check if the given piece has a winning position"""
    # Check horizontal locations
    for c in range (cols - 3):
        for r in range (rows):
            all_match = True
            for i in range (4):
                if board [r] [c + i] != piece:
                    all_match = False
                    break
            if all_match:
                return True
    
    # Check vertical locations
    for c in range (cols):
        for r in range (rows - 3):
            all_match = True
            for i in range (4):
                if board [r + i] [c] != piece:
                    all_match = False
                    break
            if all_match:
                return True
    
    # Check positively sloped diagonals
    for c in range (cols - 3):
        for r in range (rows - 3):
            all_match = True
            for i in range (4):
                if board [r + i] [c + i] != piece:
                    all_match = False
                    break
            if all_match:
                return True
    
    # Check negatively sloped diagonals
    for c in range (cols - 3):
        for r in range (3, rows):
            all_match = True
            for i in range (4):
                if board [r - i] [c + i] != piece:
                    all_match = False
                    break
            if all_match:
                return True
    
    return False

def get_valid_locations (board):
    """Get all columns where a move is possible"""
    valid_cols = []
    for c in range (cols):
        if is_valid (board, c):
            valid_cols.append (c)
    return valid_cols

def score_position (board, piece):
    """Score the current board position for the given piece"""
    score = 0
    
    # Score center column
    center = []
    for r in range (rows):
        center.append (board [r] [cols // 2])
    
    piece_count = 0
    for cell in center:
        if cell == piece:
            piece_count += 1
    score += piece_count * 3
    
    return score

def is_terminal (board):
    """Check if the game is over"""
    return winning_move (board, human) or winning_move (board, AI) or len (get_valid_locations (board)) == 0

# ================== AI Functions ==================
def minimax (board, depth, alpha, beta, maximizing):
    """Minimax algorithm with alpha-beta pruning"""
    # Limit depth to 6
    if depth > 6:
        depth = 6
    
    valid_locations = get_valid_locations (board)
    terminal = is_terminal (board)
    
    if depth == 0 or terminal:
        if terminal:
            if winning_move (board, AI):
                return (None, 1000000)
            elif winning_move (board, human):
                return (None, -1000000)
            else:
                return (None, 0)
        return (None, score_position (board, AI))

    # Maximizing player (AI's turn)
    if maximizing:
        # Start with the lowest possible value
        value = -float ('inf')  
        best_col = valid_locations [0]
        
        for col in valid_locations:
            row = get_next_row (board, col)
            b_copy = []
            for r in board:
                b_copy.append (r [ : ])
            drop_piece (b_copy, row, col, AI)
            
            _, new_score = minimax (b_copy, depth - 1, alpha, beta, False)
            
            if new_score > value:
                value = new_score
                best_col = col
            
            alpha = max (alpha, value)
            
            if alpha >= beta:
                break
        
        return best_col, value
    
    # Minimizing player (Human's turn)
    else:
        # Start with the highest possible value
        value = float ('inf')  
        best_col = valid_locations [0]
        
        for col in valid_locations:
            row = get_next_row (board, col)
            b_copy = []
            for r in board:
                b_copy.append (r [ : ])
            drop_piece (b_copy, row, col, human)
            
            _, new_score = minimax (b_copy, depth - 1, alpha, beta, True)
            
            if new_score < value:
                value = new_score
                best_col = col
            
            beta = min (beta, value)
            
            if alpha >= beta:
                break
        
        return best_col, value

# ================== Main Game Loop ==================
def play_game ():
    """Main game loop"""
    board = create_board ()
    print_board (board)
    
    turn = 0
    while True:
        if turn % 2 == 0:
            print ()
            col = int (input ("Player (1-7): ")) - 1
            print ()
            if is_valid (board, col):
                row = get_next_row (board, col)
                drop_piece (board, row, col, human)
                if winning_move (board, human):
                    print_board (board)
                    print ()
                    print ("Human wins!")
                    print ()
                    break
        else:
            print ()
            print ("AI thinking...")
            print ()
            col, _ = minimax (board, max_depth, -float ('inf'), float ('inf'), True)
            if is_valid (board, col):
                row = get_next_row (board, col)
                drop_piece (board, row, col, AI)
                if winning_move (board, AI):
                    print_board (board)
                    print ()
                    print ("AI wins!")
                    print ()
                    break

        print_board (board)
        if len (get_valid_locations (board)) == 0:
            print ()
            print ("Game is a draw!")
            print ()
            break

        turn += 1

play_game ()
