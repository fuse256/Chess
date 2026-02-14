from piece import Piece

class Knight(Piece):
    def __init__(self,piece_colour,boardManager,inspectSquare,moveManager,getPossibleMoves,gameState,Rank,File):
 
        super().__init__(piece_colour)
        self._notation = 'N'
        self._value = 320
        self.__white_piece_square_table = [
            [-50,-40,-30,-30,-30,-30,-40,-50],
            [-40,-20,  0,  0,  0,  0,-20,-40],
            [-30,  0, 10, 15, 15, 10,  0,-30],
            [-30,  5, 15, 20, 20, 15,  5,-30],
            [-30,  0, 15, 20, 20, 15,  0,-30],
            [ -30,  5, 10, 15, 15, 10,  5,-30],
            [-40,-20,  0,  5,  5,  0,-20,-40],
            [ -50,-40,-30,-30,-30,-30,-40,-50]
            ]
        self.__black_piece_square_table = self.flip_piece_square(self.__white_piece_square_table)
        self.__inspectSquare = inspectSquare
        self._Rank = Rank
        self._File = File
        self.__boardManager = boardManager
        self.__boardManager.AddToList(self)
    
    #retrieve the valid moves of the knight
    def GetValidMoves(self,current_colour):
        moves = []
        matrix1 = [1,-1]
        matrix2 = [2,-2]
        for offset_1 in range(len(matrix1)):
            for offset_2 in range(len(matrix2)):
                #loops through all the squares it can move to in an L shape - 2 along 1 vertical or 1 along and 2 vertical
                if self.__inspectSquare.CheckInBounds(self._Rank+matrix1[offset_1],self._File+matrix2[offset_2]) and not self.__inspectSquare.CheckForFriendlyPiece(self._Rank+matrix1[offset_1],self._File+matrix2[offset_2],self._piece_colour):
                   moves.append([self._Rank+matrix1[offset_1],self._File+matrix2[offset_2]])
                if self.__inspectSquare.CheckInBounds(self._Rank+matrix2[offset_2],self._File+matrix1[offset_1]) and not self.__inspectSquare.CheckForFriendlyPiece(self._Rank+matrix2[offset_2],self._File+matrix1[offset_1],self._piece_colour):
                   moves.append([self._Rank+matrix2[offset_2],self._File+matrix1[offset_1]])
        return moves

    #retrieve white piece square table
    def GetWhitePieceSquareTable(self):
        return self.__white_piece_square_table
     
    #retrieve black piece square table
    def GetBlackPieceSquareTable(self):
        return self.__black_piece_square_table
