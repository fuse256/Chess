from piece import Piece

class Pawn(Piece):

    def __init__(self,piece_colour,boardManager,inspectSquare,moveManager,getPossibleMoves,gameState,Rank,File):
        super().__init__(piece_colour)
        self._notation = 'P'
        self._value = 100
        self.__white_piece_square_table = [
            [0,  0,  0,  0,  0,  0,  0,  0], #note these are white benefits - high value is good so must *-1 for black
            [50, 50, 50, 50, 50, 50, 50, 50],
            [10, 10, 20, 30, 30, 20, 10, 10],
            [5,  5, 10, 25, 25, 10,  5,  5],
            [0,  0,  0, 20, 20,  0,  0,  0],
            [5, -5,-10,  0,  0,-10, -5,  5],
            [5, 10, 10,-20,-20, 10, 10,  5],
            [0,  0,  0,  0,  0,  0,  0,  0]]
        self.__black_piece_square_table = self.flip_piece_square(self.__white_piece_square_table)
        self.__inspectSquare = inspectSquare
        self.__moveManager = moveManager
        self._Rank = Rank
        self._File = File
        self.__boardManager = boardManager
        self.__boardManager.AddToList(self)
 
    #get the valid moves of the pawn
    def GetValidMoves(self,current_colour,isEnPassantCheck=False):
        moves = []
        #apply an offset here so we don't have to flip the board - by default oriented white at end 
        if current_colour == 'B':
            offset = 1
        else:
            offset = -1
        if isEnPassantCheck == False:
            if 0<=self._Rank+offset<=7:
                if not self.__inspectSquare.CheckForPiece(self._Rank+offset,self._File):
                    #move one square
                    moves.append([self._Rank+offset,self._File])
                #look for possible capture moves one square diagonally
                if self._File -1 >=0 and self.__inspectSquare.CheckForEnemyPiece(self._Rank+offset,self._File-1,self._piece_colour):
                    moves.append([self._Rank+offset,self._File-1])
                if self._File+1<=7 and self.__inspectSquare.CheckForEnemyPiece(self._Rank+offset,self._File+1,self._piece_colour):
                    moves.append([self._Rank+offset,self._File+1])
            if self.onStartingRank() and 0<=self._Rank +(2*offset)<=7: 
                #if on starting rank can move 2 if squares it moves over are empty
                if not self.__inspectSquare.CheckForPiece(self._Rank+offset,self._File) and not self.__inspectSquare.CheckForPiece(self._Rank+(2*offset),self._File):
                    moves.append([self._Rank+(2*offset),self._File])
        if len(self.__moveManager.GetMoveList())>=2: 
           #no en passants possible earlier
           last_move = self.__moveManager.GetLastMove() #initialrank,initialfile,finalrank,finalfile,initial piece,captured piece 
           piece = last_move[4]
           finalrank = last_move[2]
           initialrank = last_move[0]
           finalfile = last_move[3]
           if isinstance(piece,Pawn) and (abs(finalrank - initialrank) == 2) and finalrank == self._Rank:
                #don't need to check for piece as enemy pawn move forward 2 checked it
               if finalfile == self._File+1 or finalfile == self._File-1: 
                   #add the en passant move
                   if self._piece_colour == 'W':
                      moves.append([self._Rank-1,finalfile])
                   else:
                      moves.append([self._Rank+1,finalfile])
        return moves
 
    #retrieve whether the pawn is still on starting rank
    def onStartingRank(self):
        if self._piece_colour == 'W' and self._Rank == 6:
            return True
        if self._piece_colour == 'B' and self._Rank == 1:
            return True
        return False

    #retrieve the white piece square table
    def GetWhitePieceSquareTable(self):
        return self.__white_piece_square_table
     
    #retrieve the black piece square table
    def GetBlackPieceSquareTable(self):
        return self.__black_piece_square_table
