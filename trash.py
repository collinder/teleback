def print_message_details(message):
    # Basic message info
    print(f"Message ID: {message.id}")
    print(f"Date: {message.date}")
    
    # Message content
    if message.text:
        print(f"Text: {message.text[:100]}...")  # Print first 100 chars
    
    # Sender information
    if message.sender:
        sender = message.sender
        print(f"Sender ID: {sender.id}")
        if hasattr(sender, 'first_name'):
            print(f"Sender name: {sender.first_name} {getattr(sender, 'last_name', '')}")
        elif hasattr(sender, 'title'):
            print(f"Sender title: {sender.title}")
    
    # Media content
    if message.media:
        print("Media attached:")
        print(f"Media type: {type(message.media)}")
        
        # Photo specific
        if hasattr(message.media, 'photo'):
            print("This is a photo")
            print(f"Photo ID: {message.media.photo.id}")
        
        # Document specific
        elif hasattr(message.media, 'document'):
            doc = message.media.document
            print(f"Document ID: {doc.id}")
            print(f"File name: {[attr.file_name for attr in doc.attributes if hasattr(attr, 'file_name')]}")
            print(f"Size: {doc.size} bytes")
    
    # Reply information
    if message.reply_to:
        print(f"Reply to message ID: {message.reply_to.reply_to_msg_id}")
    
    # Reactions
    if message.reactions:
        print("Reactions:")
        for reaction in message.reactions.results:
            print(f"{reaction.reaction}: {reaction.count}")
    
    # Views (for channels)
    if message.views:
        print(f"Views: {message.views}")
    
    print("-" * 40)
