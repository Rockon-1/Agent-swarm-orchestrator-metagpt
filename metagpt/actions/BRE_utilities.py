from collections import defaultdict
from metagpt.utils.singleton import Singleton

class BRE_util(metaclass=Singleton):
    def __init__(self):
        self._result = []
        self.folder_name = "BRE_REPORTS"        
        # self.file='Tic-tac-toe.cbl'   #'adding.cbl'
        self._code = []
    #     self.code ="""   
    #    IDENTIFICATION DIVISION.
    #    PROGRAM-ID. SimpleAdd.
 
    #    DATA DIVISION.
    #    WORKING-STORAGE SECTION.
    #    01 WS-NUMBER PIC 9(3).
    #    01 WS-RESULT PIC 9(3).
 
    #    PROCEDURE DIVISION.
    #    MAIN-LOGIC.
    #        DISPLAY "Enter a number (up to 3 digits): ".
    #        ACCEPT WS-NUMBER.
 
    #        ADD 10 TO WS-NUMBER GIVING WS-RESULT.
 
    #        DISPLAY "The result after adding 10 is: ", WS-RESULT.
 
    #        STOP RUN."""
        self._token_count = -1
        self._tokenThreshold_value = 1000
        self.thresholdScore : float = 90
        self._chunks =  []       
             #[]
           #self.code   #empty list to store chunks
        self._BRE = defaultdict(list)
           # empty string to store business requirements
        self._BREResult=0
        self.reviewFeedback =defaultdict(list)

        self._BRE_Generator_PROMPT_TEMPLATE: str = """ You are a business requirement extraction expert, Now analyze the below provided cobol code
    And extract all the business requirement from it.
    Only list the business requirement from the cobol code, DO NOT HALUCINATE.
    code: {code}
 
    Return: Only Return the business requirements from the code in response.

    Highlight any conditional statements, loops, or data manipulations that are critical to understanding the business rules, ensuring they are accurately described using points.
    """

    # Getter and setter for result
    @property
    def result(self):
        return self._result

    @result.setter
    def result(self, value):
        self._result = value

    # Getter and setter for code
    @property
    def code(self):
        return self._code

    @code.setter
    def code(self, value):
        self._code = value

    # Getter and setter for token_count
    @property
    def token_count(self):
        return self._token_count

    @token_count.setter
    def token_count(self, value):
        self._token_count = value

    # Getter and setter for threshold_value
    @property
    def tokenThreshold_value(self):
        return self._tokenThreshold_value

    @tokenThreshold_value.setter
    def threshold_value(self, value):
        self._tokenThreshold_value = value

    # Getter and setter for chunks
    @property
    def chunks(self):
        return self._chunks
    
    @chunks.setter
    def chunks(self, value):
        # self.chunksPresent = True
        self._chunks = value

    # Getter and setter for BRE
    @property
    def BRE(self):
        return self._BRE
    
    @BRE.setter
    def BRE(self, value):
        self._BRE = value

    # Getter and setter for BREResult
    @property
    def BREResult(self):
        return self._BREResult
    
    @BREResult.setter
    def BREResult(self, value):
        self._BREResult = value

    # Getter for BRE_Generator_PROMPT_TEMPLATE
    @property
    def BRE_Generator_PROMPT_TEMPLATE(self):
        return self._BRE_Generator_PROMPT_TEMPLATE