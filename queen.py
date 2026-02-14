from piece import Piece

class Queen(Piece):
 
 
    def __init__(self,piece_colour,boardManager,inspectSquare,moveManager,getPossibleMoves,gameState,Rank,File):
 
        super().__init__(piece_colour)
        self._notation = 'Q'
        self._value = 900
        self.__white_piece_square_table = [
            [-20,-10,-10, -5, -5,-10,-10,-20],
            [-10,  0,  0,  0,  0,  0,  0,-10],
            [-10,  0,  5,  5,  5,  5,  0,-10],
            [-5,  0,  5,  5,  5,  5,  0, -5],
            [0,  0,  5,  5,  5,  5,  0, -5],
            [-10,  5,  5,  5,  5,  5,  0,-10],
            [-10,  0,  5,  0,  0,  0,  0,-10],
            [-20,-10,-10, -5, -5,-10,-10,-20]
            ]
        self.__black_piece_square_table = self.flip_piece_square(self.__white_piece_square_table)
        self.__getPossibleMoves = getPossibleMoves
        self._Rank = Rank
        self._File = File
        self.__boardManager = boardManager
        self.__boardManager.AddToList(self)
    
    #returns a list of all valid moves for this rook without accounting for checks
    def GetValidMoves(self,current_colour):
        moves = self.__getPossibleMoves.GetRookQueenMovement(self._Rank,self._File,current_colour) + self.__getPossibleMoves.GetBishopQueenMovement(self._Rank,self._File,current_colour)
        return moves

    #retrieving the white piece square table    
    def GetWhitePieceSquareTable(self):
        return self.__white_piece_square_table
    
    #retrieving the black piece square table
    def GetBlackPieceSquareTable(self):
        return self.__black_piece_square_table
