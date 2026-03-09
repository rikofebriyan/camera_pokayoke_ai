# sequence_engine.py

class SequenceEngine:

    def __init__(self,max_step=5):

        self.current_step = 1
        self.max_step = max_step

    def update(self,step):

        if step == self.current_step:

            print("STEP OK:",step)

            self.current_step += 1

        elif step > self.current_step:

            print("STEP SKIPPED")

        elif step < self.current_step:

            print("STEP REPEAT")

        if self.current_step > self.max_step:

            print("CYCLE COMPLETE")

            self.current_step = 1