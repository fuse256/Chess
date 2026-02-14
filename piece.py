from abc import ABC, abstractmethod

class Piece(ABC):
    
    def __init__(self,piece_colour):
        self._piece_colour = piece_colour
    
    #retrieves value of the piece
    def GetValue(self):
        return self._value

    #retrieves colour of the piece
    def GetPieceColour(self):
        return self._piece_colour
    
    #retrieves the type of piece as a character, ie P,N,B,R,Q,K
    def GetNotation(self):
        return self._notation

    #retrieves the current location of the piece
    def GetLocation(self):
        return self._Rank,self._File

    #updates the location
    def SetLocation(self,Rank,File):
        self._Rank = Rank
        self._File = File

    #reverses the piece square table for white so it's equivalent can be used for black     
    def flip_piece_square(self,piece_square):
        flipped_piece_square = []
        for position in piece_square[::-1]:
           flipped_piece_square.append(position[::-1])
        return flipped_piece_square

    #allows for direct comparison of specific groups of instances of a certain piece class
    def __str__(self):
        return self._piece_colour + self._notation

    #provides a blueprint for the pieces which inherit from this class, they must provide an implementation
    @abstractmethod    
    def GetValidMoves(self,current_colour):
        pass

    @abstractmethod
    def GetWhitePieceSquareTable(self):
        pass

    @abstractmethod    
    def GetBlackPieceSquareTable(self):
        pass
