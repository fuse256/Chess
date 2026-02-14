from rook import Rook
from queen import Queen
from bishop import Bishop



class GetPossibleMoves:
    def __init__(self,inspectSquare,boardManager):
        self.__inspectSquare = inspectSquare
        self.__boardManager = boardManager
        self.__Board = self.__boardManager.GetBoard()

    #This method searches the rank or file of the square for enemy pieces that can attack
    def SearchVerticalHorizontal(self,Rank,File,rank_offset,file_offset,current_colour):
        initial_rank_offset = rank_offset
        initial_file_offset = file_offset
        search_dir = True
        while search_dir == True:
           #if not in bounds or there's a piece there must stop searching since can't jump over pieces
           if not self.__inspectSquare.CheckInBounds(Rank+rank_offset,File+file_offset) or self.__inspectSquare.CheckForPiece(Rank+rank_offset,File+file_offset):
              search_dir = False
           else:
              #otherwise keep searching further
              rank_offset +=initial_rank_offset
              file_offset += initial_file_offset
        # if reached piece see if it's an enemy piece
        if self.__inspectSquare.CheckInBounds(Rank+rank_offset,File+file_offset) and self.__inspectSquare.CheckForEnemyPiece(Rank+rank_offset,File+file_offset,current_colour):
            piece = self.__Board[Rank+rank_offset][File+file_offset]
            #only a rook or queen can be attacking the square along a rank or a file
            if isinstance(piece,Rook) or isinstance(piece,Queen):
                #it is an attack
                return True
        #not this specific attack type
        return False
 
    #loop through all of the possible diagonals of the square for an enemy piece that can give check
    def GetDiagonals(self,Rank,File,current_colour):
        for offset_1 in range(-1,2):
            for offset_2 in range(-1,2):
                if offset_1!=0 and offset_2 !=0:
                   isCheck = self.GetDiagonal(Rank,File,offset_1,offset_2,current_colour)
                   if isCheck == True:
                       return True
        return False
 
    #sets the direction that is being travelled
    def GetOffset(self,offset):
        if offset <0:
            return -1
        else:
            return 1
     
    #method here searches the diagonals of the square for enemy pieces that are attacking along a diagonal
    def GetDiagonal(self,Rank,File,rank_offset,file_offset,current_colour):
        #the specific diagonals that are being searched
        adjust_rank_offset = self.GetOffset(rank_offset)
        adjust_file_offset = self.GetOffset(file_offset)
        while self.__inspectSquare.CheckInBounds(Rank+rank_offset,File+file_offset) and not self.__inspectSquare.CheckForPiece(Rank+rank_offset,File+file_offset):
            rank_offset+= adjust_rank_offset
            file_offset+=adjust_file_offset
        if self.__inspectSquare.CheckInBounds(Rank+rank_offset,File+file_offset) and self.__inspectSquare.CheckForEnemyPiece(Rank+rank_offset,File+file_offset,current_colour):
            piece = self.__Board[Rank+rank_offset][File+file_offset]
            #enemy piece here
            if isinstance(piece,Bishop) or isinstance(piece,Queen):
               #is a square attack
               return True
        #not this type of square attack
        return False
    
    #gets the possible moves of a rook or a queen along a rank or file in each direction
    def GetRookQueenMovement(self,Rank,File,current_colour):
        moves = []
        moves = self.SearchDirection(Rank,File,-1,0,moves,current_colour)
        moves = self.SearchDirection(Rank,File,1,0,moves,current_colour)
        moves = self.SearchDirection(Rank,File,0,1,moves,current_colour)
        moves = self.SearchDirection(Rank,File,0,-1,moves,current_colour)
        return moves
 
    #searches each specified direction along a rank or file to add possible moves for rook/queen
    def SearchDirection(self,Rank,File,rank_offset,file_offset,moves,current_colour):
        initial_rank_offset = rank_offset
        initial_file_offset = file_offset
        search_dir = True
        while search_dir == True:
           if not self.__inspectSquare.CheckInBounds(Rank+rank_offset,File+file_offset) or self.__inspectSquare.CheckForPiece(Rank+rank_offset,File+file_offset):
              #stop searching if there's a piece can't move over them can only move up to and possibly including if it's a valid capture
              search_dir = False
           else:
              #otherwise it's a possible square that can be moved to, add it
              moves.append([Rank+rank_offset,File+file_offset])
              #move to next square
              rank_offset +=initial_rank_offset
              file_offset += initial_file_offset
        #if it's an enemy piece on end square then that is also a possible move so add it
        if self.__inspectSquare.CheckInBounds(Rank+rank_offset,File+file_offset) and self.__inspectSquare.CheckForEnemyPiece(Rank+rank_offset,File+file_offset,current_colour):
            moves.append([Rank+rank_offset,File+file_offset])
        return moves
 
    #gets movement of bishop and queen along diagonals, searches through each one
    def GetBishopQueenMovement(self,Rank,File,current_colour):
        moves = []
        for offset_1 in range(-1,2):
            for offset_2 in range(-1,2):
                if offset_1!=0 and offset_2 !=0:
                   moves = self.CheckDiagonal(Rank,File,offset_1,offset_2,moves,current_colour)
        return moves
 
    #checks the diagonal for possible moves to add to bishop/queen diagonals
    def CheckDiagonal(self,Rank,File,rank_offset,file_offset,moves,current_colour):
        adjust_rank_offset = self.GetOffset(rank_offset)
        adjust_file_offset = self.GetOffset(file_offset)
        while self.__inspectSquare.CheckInBounds(Rank+rank_offset,File+file_offset) and not self.__inspectSquare.CheckForPiece(Rank+rank_offset,File+file_offset):
            moves.append([Rank+rank_offset,File+file_offset])
            #continue moving along the diagonal while the squares are empty
            rank_offset+= adjust_rank_offset
            file_offset+=adjust_file_offset
        #add on enemy piece capture at final square
        if self.__inspectSquare.CheckInBounds(Rank+rank_offset,File+file_offset) and self.__inspectSquare.CheckForEnemyPiece(Rank+rank_offset,File+file_offset,current_colour):
            moves.append([Rank+rank_offset,File+file_offset])
        return moves
