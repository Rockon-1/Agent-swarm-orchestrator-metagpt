    IDENTIFICATION DIVISION.
       PROGRAM-ID. SimpleAdd.
 
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-NUMBER PIC 9(3).
       01 WS-RESULT PIC 9(3).
 
       PROCEDURE DIVISION.
       MAIN-LOGIC.
           DISPLAY "Enter a number (up to 3 digits): ".
           ACCEPT WS-NUMBER.
 
           ADD 10 TO WS-NUMBER GIVING WS-RESULT.
 
           DISPLAY "The result after adding 10 is: ", WS-RESULT.
 
           STOP RUN.