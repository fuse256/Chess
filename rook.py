from piece import Piece

class Rook(Piece):
    def __init__(self,piece_colour,boardManager,inspectSquare,moveManager,getPossibleMoves,gameState,Rank,File):
 
        super().__init__(piece_colour)
        self._value = 500
        self._notation = 'R'
        self.__hasMoved = False
        self.__white_piece_square_table = [
              [0,  0,  0,  0,  0,  0,  0,  0],
              [5, 10, 10, 10, 10, 10, 10,  5],
              [-5,  0,  0,  0,  0,  0,  0, -5],
              [-5,  0,  0,  0,  0,  0,  0, -5],
              [-5,  0,  0,  0,  0,  0,  0, -5],
              [-5,  0,  0,  0,  0,  0,  0, -5],
              [-5,  0,  0,  0,  0,  0,  0, -5],
              [0,  0,  0,  5,  5,  0,  0,  0]
              ]
        self.__black_piece_square_table = self.flip_piece_square(self.__white_piece_square_table)
        self.__getPossibleMoves = getPossibleMoves
        self._Rank = Rank
        self._File = File
        self.__boardManager = boardManager
        self.__boardManager.AddToList(self)

    #returns a list of all valid moves for this rook without accounting for checks 
    def GetValidMoves(self,current_colour):
        moves = self.__getPossibleMoves.GetRookQueenMovement(self._Rank,self._File,current_colour)
        return moves

    #returns whether the rook has moved already - needed since if it's moved then can't castle with this rook
    def GetHasMoved(self):
        return self.__hasMoved

    #updating the rook's has moved status
    def SetHasMoved(self,state):
        self.__hasMoved = state

    #retrieving the white piece square table
    def GetWhitePieceSquareTable(self):
        return self.__white_piece_square_table
     
    #retrieving the black piece square table
    def GetBlackPieceSquareTable(self):
        return self.__black_piece_square_table
