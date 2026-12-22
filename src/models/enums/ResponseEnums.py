from enum import Enum

class response_signal(Enum):
    File_validate_sucess="File validated successfully"
    File_type_not_supported="File type not supported"
    File_size_exceeded="File size exceeded the limit"
    File_upload_failed="File upload failed"
    File_upload_success="File uploaded successfully"
    FILE_ID_ERROR="Invalid file ID"
    Chunking_Failed="File chunking failed"
    Chunking_Success="File chunking Success"
    No_Files_To_Process="No files to process"
    PROJECT_NOT_FOUND_ERROR= "project_not_found"
    INSERT_INTO_VECTORDB_ERROR="insert_into_vectordb_error"
    INSERT_INTO_VECTORDB_SUCCESS="insert_into_vectordb_successs"
    VECTORDB_COLLECTION_RETRIEVED="vectordb_collection_retrived"
    VECTORDB_SEARCH_ERROR="vectordb_search_error"
    VECTORDB_SEARCH_SUCCESS="vectordb_search_success"