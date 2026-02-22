import mne
import numpy as np
import pickle
from datetime import datetime
from pathlib import Path
from tqdm import tqdm
from Utils.ConnectivityMeasuresUtils import MeasureConnectivity as MeCon
from Utils import LoadUtils as LU
from Utils import DataBaseUtils as DBU

PreProExDir = r'D:\AIRLab_Research\Paper M\DataEpoched\SanityCheck\Final Psyco Summer (Method2).xlsx'
SetLoadDir = r"D:\AIRLab_Research\Paper M\DataRawICACleaned\\"
ConnSaveDir = r'D:\AIRLab_Research\Paper M\CalculatedData\\'
DataBaseDir = r'D:\AIRLab_Research\Paper M\CalculatedData\Properties\DataProperties.sqlite'

Fs = 1000

Start, End = -1, 2
FLen = (End - Start) * Fs
Baseline = (-0.2, 0)

WinLen = 1000
OL = 0.75

Win2MeanStPo = np.arange(0, FLen - WinLen, int(WinLen * (1 - OL)))
# TimeVec = np.linspace(Start + WinLen / Fs, End, Win2MeanStPo.shape[0])
# Channels2Inv = np.array([7, 16, 25, 34, 43, 50, 54])
Channels2Inv = np.array([5, 7, 9,
                         12, 14, 16, 18, 20,
                         23, 25, 27,
                         33, 34, 35,
                         43,
                         50,
                         53, 54, 55])

Measures = ['PLI', 'dPLI', 'wPLI', 'PLV']

Si = -1

EEGAvailableSubjects = LU.get_Sn_numbers(SetLoadDir)

"""
    1 : "StimOff",
    2 : "StimOn",
    3 : "RighResponse",
    4 : "LeftResponse",
"""
AnnEvents = {
    
    "StimOff": 1, 
    "StimOn": 2,
    # "Response": [3, 4]

}

FrequencyBands = [[22, 24], # Entrainment
                  [25, 27], # Entrainment
                  [32, 34], # Entrainment
                  [17, 19], # Sham
                  [35, 37],
                  [4, 8],
                  [8, 12]] # Sham

if Si == -1:

    Subjects = EEGAvailableSubjects

elif type(Si) in [int, float]:

    Subjects = [Si]

else:

    Subjects = Si

if not Path(DataBaseDir).is_file():

    DBU.FCC_init_db(DataBaseDir)

for Subject_Index in tqdm(Subjects):

    Subject = 'S' + str(Subject_Index)

    print(f'Subject {Subject} is under EXTRACTION ...')
    RawFile = mne.io.read_raw_eeglab(SetLoadDir + Subject + ".set", preload=True, verbose=0)

    FilteredBands = []

    for FrequencyBand in FrequencyBands:

        FilteredBands.append(RawFile.copy().filter(l_freq = FrequencyBand[0], h_freq = FrequencyBand[1], phase = 'zero', verbose = 0))

    FreqBandData = []

    for Filtered in FilteredBands:
        
        events, event_id = mne.events_from_annotations(Filtered, verbose = 0)

        FilteredEpochs = []


        for Event in AnnEvents:

            EventID = AnnEvents[Event]

            # print(Event)

            epochs = mne.Epochs(
                Filtered,
                events,
                event_id = EventID,
                tmin = Start,
                tmax = End,
                baseline = Baseline,
                preload = True,
                reject_by_annotation=True,
                verbose = 0
            )

            FilteredEpochs.append(epochs)

        FreqBandData.append(FilteredEpochs)

    ThisAllMeasures = []

    for FilteredEpochs in FreqBandData:
        
        ThisNotAll = [[],
                [],
                [],
                []]

        for FilteredEpoch in FilteredEpochs:

            Data = FilteredEpoch.get_data()[:, Channels2Inv, :]

            ERPData = np.mean(Data, axis = 0)

            for iM, Measure in enumerate(Measures):
                
                t_ = MeCon(ERPData, type = Measure, Win2MeanStPo = Win2MeanStPo, Channels2Inv = Channels2Inv, WinLen = WinLen)

                ThisNotAll[iM].append(t_)

        ThisAllMeasures.append(ThisNotAll)

    # SubjectData2S[Subject] = ThisAllMeasures

    TotalFileData = {'Connectivity Data': ThisAllMeasures,
                    'Involved Channels': Channels2Inv,
                    'Measures': Measures,
                    'Frequency Bands': FrequencyBands,
                    'Events': AnnEvents,
                    'Other Specs': {'WinLen': WinLen,
                                    'Start - End': [Start, End],
                                    'Overlap': OL,
                                    'Baseline': Baseline}}

    now = datetime.now()
    FileName = 'CalculateConnectivity-' + now.strftime("%Y%m%d-%M%H%S") + '_' + Subject + '.pickle'

    with open(ConnSaveDir + FileName, "wb") as f:

        pickle.dump(TotalFileData, f, protocol=pickle.HIGHEST_PROTOCOL)

    for iE, Event in enumerate(AnnEvents):

        for iM, Measure in enumerate(Measures):

            for iFB, FrequencyBand in enumerate(FrequencyBands):

                DBU.FCC_insert_file_property(run_id = now.strftime("%Y%m%d-%M%H%S") + '_' + Subject + f'-E{iE}-M{iM}-F{iFB}',
                                             session_id = now.strftime("%Y%m%d-%M%H%S") + '_' + Subject,
                                             subject_id = Subject,
                                             time_window = [Start, End],
                                             baseline = Baseline,
                                             overlap_ratio = OL,
                                             channels = Channels2Inv,
                                             measure = Measure,
                                             freq_range = FrequencyBand,
                                             event = Event,
                                             db_path = DataBaseDir)