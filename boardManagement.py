
from knight import Knight
from king import King
class BoardManagement:
    def __init__(self,Board):
        self.__Board = Board
        #dictionary here to store all the pieces is much quicker to find specific pieces than looping through the Board
        self.__piece_storage = {
          'K' : [],
          'Q' : [],
          'R' : [],
          'B': [],
          'N': [],
          'P' : []
        }
        #stores all the board states to detect draw by threefold repetition
        self.__boardStates = []
    
    #method here makes a specified piece at a Rank,File
    #updates it's location
    def MakePiece(self,Rank,File,item):
        self.__Board[Rank][File] = item
        if item != None:
           item.SetLocation(Rank,File)

    #retrieves board states list
    def GetBoardStates(self):
        return self.__boardStates

    #method adds current board and the full valid move list to the board state since both must be equal for draw by threefold repetition
    def AddToBoardStates(self,en_passant_moves,castling_moves,playerToMove):
        #will be more computationally efficient to store the board states as a string along
        #for draw by three move rule - must be same player to move, pieces of same type and colour in all same squares, and same en passant and castling possibilities
        #thus much more efficient to specifically get en passant and castling moves here than every move possible
        current_position = ''
        for row in self.__Board:
            for item in row:
                current_position += str(item)
        for move in en_passant_moves:
            for item in move:
                current_position += str(item)
        for move in castling_moves:
            for item in move:
                current_position += str(item)
        current_position += playerToMove
        self.__boardStates.append(current_position)

    def RemoveFromBoardStates(self):
        self.__boardStates.pop()
    
    #sets the board once it is created
    def SetBoard(self,Board):
      self.__Board = Board

    #deletes a piece at a Rank,File
    def DeletePiece(self,Rank,File):
        piece = self.__Board[Rank][File]
        self.__Board[Rank][File] = None
        del piece
    
    #retrieves the board
    def GetBoard(self):
        return self.__Board

    #updates the board - plays the move
    def UpdateBoard(self,initialsquare,finalsquare): #initialsquare = [rank,file]
        piece = self.__Board[initialsquare[0]][initialsquare[1]]
        self.__Board[initialsquare[0]][initialsquare[1]] = None 
        self.__Board[finalsquare[0]][finalsquare[1]] = piece
    
    #used for drawing the board - flips it if necessary to handle black since by default is white oriented
    def flipBoard(self):
        #reverses all rows
        self.__Board.reverse()
        #reverses all the columns within each row
        for row in self.__Board:
            row.reverse()
        #I do it this way to ensure the board is modified within it's place in memory - 
        #not make a new memory location since then modifications would be to different locations, would need to retrieve repeatedly the board
     
    #get a specified piece list from storage
    def GetList(self,notation):
      piece_list = self.__piece_storage[notation]
      return piece_list
      
    #add a piece to it's appropriate piece list    
    def AddToList(self,item):
      #item is piece object
      notation = item.GetNotation()
      piece_list = self.__piece_storage[notation]
      piece_list.append(item)
    
    #removes an item from the list on a capture
    def RemoveFromList(self,item):
      if item != None:
         notation = item.GetNotation()
         piece_list = self.__piece_storage[notation]
         piece_found = False
         index = 0
         #only passing in an item that would be in list thus no concern of infinite loop here
         while piece_found == False and index<=len(piece_list)-1:
           if piece_list[index] == item:
             piece_found = True
             piece_list.remove(item)
           else:
             index+=1

    def CheckSquareAttacked(self,current_colour,hasPlayedMove,lookingforCheck,getPossibleMoves,gameState,inspectSquare,Rank=None,File=None):
        #it is possible to see if it's a check by getting all the valid moves of opponent pieces, then seeing if any of them attack the king
        #but this, while easier is extremely time inefficient so I specifically search for piece types and every possible way they can give a check
        #quicker to do king list than search board for the king
        if lookingforCheck == True:
            king_list = self.GetList('K')
            for king in king_list:
                if king.GetPieceColour() == current_colour:
                    Rank,File = king.GetLocation()
        #can't just get valid moves of enemy pieces onto king as that is very inefficient
        #looping through rank and file of king for R/Q
        isAttackdir1 = getPossibleMoves.SearchVerticalHorizontal(Rank,File,-1,0,current_colour)
        isAttackdir2 = getPossibleMoves.SearchVerticalHorizontal(Rank,File,1,0,current_colour)
        isAttackdir3 = getPossibleMoves.SearchVerticalHorizontal(Rank,File,0,1,current_colour)
        isAttackdir4 = getPossibleMoves.SearchVerticalHorizontal(Rank,File,0,-1,current_colour)
        if isAttackdir1 == True or isAttackdir2 == True or isAttackdir3 == True or isAttackdir4 == True:
            if hasPlayedMove == True and lookingforCheck == True:
                print('Check!')
            return True
        #let's check for knights here that can move to the square of the king
        matrix1 = [1,-1]
        matrix2 = [2,-2]
        for offset_1 in range(len(matrix1)):
            for offset_2 in range(len(matrix2)):
                if inspectSquare.CheckInBounds(Rank+matrix1[offset_1],File+matrix2[offset_2]) and inspectSquare.CheckForEnemyPiece(Rank+matrix1[offset_1],File+matrix2[offset_2],current_colour):
                    piece = self.__Board[Rank+matrix1[offset_1]][File+matrix2[offset_2]]
                    if isinstance(piece,Knight):
                        if hasPlayedMove == True and lookingforCheck == True:
                           print('Check!')
                        return True
                if inspectSquare.CheckInBounds(Rank+matrix2[offset_2],File+matrix1[offset_1]) and inspectSquare.CheckForEnemyPiece(Rank+matrix2[offset_2],File+matrix1[offset_1],current_colour):
                    piece = self.__Board[Rank+matrix2[offset_2]][File+matrix1[offset_1]]
                    #enemy piece on a square which if a knight is on it would be giving check
                    if isinstance(piece,Knight):
                        if hasPlayedMove == True and lookingforCheck == True:
                           #may not have actually played this checking move but just running it in say minimax or elsewhere so only print check if just played the move
                           print('Check!')
                        return True

        #now let's check for pawns
        if current_colour == 'W':
           isAttackdir1 = gameState.LookForPawnAttacking(-1,1,Rank,File,hasPlayedMove,current_colour)
           isAttackdir2 = gameState.LookForPawnAttacking(-1,-1,Rank,File,hasPlayedMove,current_colour)
        else:
           isAttackdir1 = gameState.LookForPawnAttacking(1,1,Rank,File,hasPlayedMove,current_colour)
           isAttackdir2 = gameState.LookForPawnAttacking(1,-1,Rank,File,hasPlayedMove,current_colour)
        if isAttackdir1 == True or isAttackdir2 == True:
           if hasPlayedMove == True and lookingforCheck == True:
                print('Check!')
           return True
        #now we check for bishops and queens
        isAttack = getPossibleMoves.GetDiagonals(Rank,File,current_colour)
        if isAttack == True:
            if hasPlayedMove == True and lookingforCheck == True:
                print('Check!')
            return True
        #now we check for a king attacking the specificied square - since the logic for not being able to do this is not handled elsewhere
        for rank_offset in range(-1,2):
            for file_offset in range(-1,2):
                if not(rank_offset == 0 and file_offset ==0) and inspectSquare.CheckInBounds(Rank+rank_offset,File+file_offset):
                    location = self.__Board[Rank+rank_offset][File+file_offset]
                    if isinstance(location,King) and inspectSquare.CheckForEnemyPiece(Rank+rank_offset,File+file_offset,current_colour):
                        return True
        #if haven't returned true - not in check
        return False
