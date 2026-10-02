## possible Libraries to use

- Librosa - Audio and music signal processing Python Library: https://librosa.org/doc/latest/index.html 
- OpenSMILE - Open-source Speech and Music Interpretation by Large-space Extraction - https://pypi.org/project/opensmile/ 
- Maya Python - https://help.autodesk.com/cloudhelp/2026/CHS/MAYA-API-REF/py_ref/ 
__Documentation is needed on what libraries are used so if running on a local system then one short script can be ran to install/verify installs for easy transistions between systems__

## Preprocessing 
____
*download_data.py* Located in src/ should not be touched. It downloads the dataset and unzips the files and puts them into data/data_raw/ it's imported in the SERENA.ipynb file and is ran from there. 
- need to decide what techniques to be used
    - Classic ML for a quick baseline 
    - Spectograms + CNN
    - Sequence Models (CRNN /LSTM/ Transformer)
    - Multimodal fusion? 


- Need to filter training set and testing set for CNN. Plan is to filter out 2 female and 2 male actors for testing. 

## Training infromation
__Initially used VGG16 for a base model, but the training results peaked out to around 40% and the model became overfitted. Researched other options for base models and will be trying a few different ones. Most notably ResNet18, which has 11M parameters and uses BatchNorm and is supposed to work better on small datasets.__

__Using the ResNet18 model does help get the validation accuracy up to around 50%__

__Could look at trying to use EfficientNet or even use ResNet-50 instead of ResNet-18__