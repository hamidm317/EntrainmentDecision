import mne
import numpy as np
from pandas import read_excel

from __future__ import annotations
from pathlib import Path
from Utils import LoadUtils as LU

PreProExDir = r'D:\AIRLab_Research\Paper M\DataEpoched\SanityCheck\Final Psyco Summer (Method2).xlsx'
SetLoadDir = r"D:\AIRLab_Research\Paper M\DataRawICACleaned\\"
EpochSaveDir = r'D:\AIRLab_Research\Paper M\DataEpoched\\'

Start, End = -0.5, 1
Baseline = (-0.2, 0)

"""
    1 : "StimOff",
    2 : "StimOn",
    3 : "RighResponse",
    4 : "LeftResponse",
"""
AnnEvents = {
    
    "StimOff": 1, 
    "StimOn": 2,
    "Response": [3, 4]

}

EEGAvailableSubjects = LU.get_Sn_numbers(SetLoadDir)

for Subi in EEGAvailableSubjects:

    Subject = 'S' + str(Subi)

    print(f'Subject {Subject} is under EXTRACTION ...')
    RawFile = mne.io.read_raw_eeglab(SetLoadDir + Subject + ".set", preload=True)
    events, event_id = mne.events_from_annotations(RawFile, verbose = 0)

    for Event in AnnEvents:

        EventID = AnnEvents[Event]

        print(Event)

        epochs = mne.Epochs(
            RawFile,
            events,
            event_id = EventID,
            tmin = Start,
            tmax = End,
            baseline = Baseline,
            preload = True,
            reject_by_annotation=True,
            verbose = 0
        )

        epochs.save(EpochSaveDir + Event + "\\" + Subject + "-epo.fif", overwrite=True)