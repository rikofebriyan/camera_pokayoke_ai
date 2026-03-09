class SequenceEngine:

    def __init__(self):

        self.sequence = []

        self.index = 0

    def set_sequence(self,seq):

        self.sequence = seq

        self.index = 0

    def reset(self):

        self.index = 0

    def update(self,gesture):

        if len(self.sequence)==0:
            return "NO_SEQUENCE"

        expected = self.sequence[self.index]

        if gesture == expected:

            self.index += 1

            if self.index >= len(self.sequence):

                self.index = 0

                return "CYCLE_COMPLETE"

            return "STEP_OK"

        else:

            return "STEP_ERROR"