from unittest.mock import patch, MagicMock
from retriever import ParkingRetriever

@patch("retriever.WeaviateVectorStore")
@patch("retriever.weaviate.connect_to_local")
def test_retriever_closes_client_on_exit(mock_connect, mock_store_class):
    mock_client = MagicMock()
    mock_connect.return_value = mock_client
    mock_store = MagicMock()
    mock_store_class.return_value = mock_store
    mock_retriever = MagicMock()
    mock_store.as_retriever.return_value = mock_retriever

    with ParkingRetriever(k=5) as retriever:
        assert retriever is mock_retriever

    mock_client.close.assert_called_once()
    mock_store.as_retriever.assert_called_once_with(search_kwargs={"k": 5})