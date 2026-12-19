from enum import Enum

class ResponseSignal(Enum):

    FILE_VALIDATED_SUCCESS = "File Validated Successfully"
    FILE_TYPE_NOT_SUPPORTED = "File Has Unsupported Type"
    FILE_UPLOADED_SUCCESS = "File Uploaded Successfully"
    FILE_EXCEEDED_SIZE = "The File Size Has Exceeded" 
    FILE_UPLOADED_FAILDED = "Faliure in Uploading The File "
    FILE_PROCESSING_FAILD = "Processing Failed"