
'USBMEMORYADDRESS Con	$400	' USB RAM starts here (set in device header file)
USBMEMORYSIZE	Con	256	' USB RAM size in bytes
USBReservedMemory Var Byte[USBMEMORYSIZE] USBMEMORYADDRESS	' Reserve memory used by USB assembler code

	Goto	gen_desc_end	' Skip over all of the USB assembler code

	Asm

;#define USB_EP0_BUFF_SIZE	8	; 8, 16, 32, or 64
;#define USB_MAX_NUM_INT		1
;#define USB_MAX_EP_NUMBER	1
#define NUM_CONFIGURATIONS	1
;#define NUM_INTERFACES		1

#define UCFG_VAL	USB_PULLUP_ENABLE|USB_INTERNAL_TRANSCEIVER|USB_FULL_SPEED|USB_PING_PONG__NO_PING_PONG
;#define UCFG_VAL	USB_PULLUP_ENABLE|USB_INTERNAL_TRANSCEIVER|USB_LOW_SPEED|USB_PING_PONG__NO_PING_PONG

;#define USE_SELF_POWER_SENSE_IO
;#define USE_USB_BUS_SENSE_IO

#define USB_POLLING

; Generic device
; Endpoints Allocation

	include	"usb_gen.asm"	; Include rest of USB files, starting with generic class code

; ******************************************************************
; This table is polled by the host immediately after USB Reset has been released.
; This table defines the maximum packet size EP0 can take.
; See section 9.6.1 of the Rev 1.0 USB specification.
; These fields are application DEPENDENT. Modify these to meet
; your specifications.
; ******************************************************************
DeviceDescriptor
	retlw	(EndDeviceDescriptor-DeviceDescriptor)/2	; Size of this descriptor in bytes
	retlw	USB_DESCRIPTOR_DEVICE	; DEVICE descriptor type
	retlw	0x01		; USB Spec Release Number in BCD format - 1.10 (low byte)
	retlw	0x01		; (high byte)
	retlw	0x00		; Class Code
	retlw	0x00		; Subclass code
	retlw	0x00		; Protocol code
	retlw	USB_EP0_BUFF_SIZE	; Max packet size for EP0
	
	retlw	low(USB_VENDORID)    ; idVendor (low byte, high byte)
	retlw	high(USB_VENDORID)   ;     
	retlw	low(USB_PRODUCTID)   ; idProduct (low byte, high byte)
	retlw	high(USB_PRODUCTID)  ;
	
    retlw	0x00		; Device release number in BCD format (low byte)
	retlw	0x00		; (high byte)
	retlw	0x01		; Manufacturer string index
	retlw	0x02		; Product string index
	retlw	0x03		; Device serial number string index
	retlw	NUM_CONFIGURATIONS	; Number of possible configurations
EndDeviceDescriptor

; ******************************************************************
; This table is retrieved by the host after the address has been set.
; This table defines the configurations available for the device.
; See section 9.6.2 of the Rev 1.0 USB specification (page 184).
; These fields are application DEPENDENT. 
; Modify these to meet your specifications.
; ******************************************************************
; Configuration pointer table
USB_CD_Ptr
Configs
	db	low Config1, high Config1
	db	upper Config1, 0

; Configuration Descriptor
Config1
	retlw	(Interface1-Config1)/2	; Size of this descriptor in bytes
	retlw	USB_DESCRIPTOR_CONFIGURATION	; CONFIGURATION descriptor type
Config1Len
	retlw	low ((EndConfig1-Config1)/2)	; Total length of data for this cfg
	retlw	high ((EndConfig1-Config1)/2)
	retlw	NUM_INTERFACES	; Number of interfaces in this cfg
	retlw	0x01		; Index value of this configuration
	retlw	0x04		; Configuration string index
	retlw	0xC0	; Attributes
	retlw	0		; Max power consumption (2X mA)
Interface1
	retlw	(Endpoint1In-Interface1)/2	; Size of this descriptor in bytes
	retlw	USB_DESCRIPTOR_INTERFACE	; INTERFACE descriptor type
	retlw	0x00		; Interface Number
	retlw	0x00		; Alternate Setting Number
	retlw	EP_USE_0		; Number of endpoints in this intf
	retlw	0xFF		; bInterfaceClass
	retlw	0x01		; Subclass code
	retlw	0xFF		; Protocol code
	retlw	0x05		; Interface string index
Endpoint1In
	retlw	(Endpoint1Out-Endpoint1In)/2	; Size of this descriptor in bytes
	retlw	USB_DESCRIPTOR_ENDPOINT	; ENDPOINT descriptor type
	retlw	USBGEN_EP_NUM|_EP_IN	;_EP01_IN	; Endpoint Address
	retlw	_INT ; Interrupt
	retlw	low (USBGEN_EP_SIZE)	; Size of the endpoint buffer in bytes (low byte)
	retlw	high (USBGEN_EP_SIZE)	; (high byte)
	retlw	0x01		; Polling interval
Endpoint1Out
	retlw	(Endpoint2In-Endpoint1Out)/2	; Size of this descriptor in bytes
	retlw	USB_DESCRIPTOR_ENDPOINT	; ENDPOINT descriptor type
	retlw	USBGEN_EP_NUM_1|_EP02_OUT	;_EP01_OUT	; Endpoint Address
	retlw	_INT		; Attributes
	retlw	low (USBGEN_EP_SIZE)	; Size of the endpoint buffer in bytes (low byte)
	retlw	high (USBGEN_EP_SIZE)	; (high byte)
	retlw	0x01		; Polling interval (1ms)
Endpoint2In
	retlw	(EndConfig1-Endpoint2In)/2	; Size of this descriptor in bytes
	retlw	USB_DESCRIPTOR_ENDPOINT	; ENDPOINT descriptor type
	retlw	USBGEN_EP_NUM_2|_EP02_IN	;_EP01_IN	; Endpoint Address
	retlw	_INT		; Attributes
	retlw	low (USBGEN_EP_SIZE)	; Size of the endpoint buffer in bytes (low byte)
	retlw	high (USBGEN_EP_SIZE)	; (high byte)
	retlw	0x01		; Polling interval
EndConfig1


; String pointer table
USB_SD_Ptr
Strings
    db  low String0, high String0
        db  upper String0, 0
    db  low String1, high String1
        db  upper String1, 0
    db  low String2, high String2
        db  upper String2, 0
    db  low String3, high String3
        db  upper String3, 0
    db  low String4, high String4
        db  upper String4, 0
    db  low String5, high String5
        db  upper String5, 0
    db  low String6, high String6
        db  upper String6, 0

; Language code string descriptor
String0
	retlw   (String1-String0)/2	; Size of this descriptor in bytes
	retlw   USB_DESCRIPTOR_STRING	; STRING descriptor type
	retlw   0x09		; Language ID as defined by MS - 0x0409 (low byte)
	retlw   0x04		; (high byte)

; iManufacture
String1
    retlw   (String2-String1)/2
    retlw   USB_DESCRIPTOR_STRING
    
        retlw   'D'
        retlw   0x00
        retlw   'C'
        retlw   0x00
        retlw   'L'
        retlw   0x00
        retlw   '-'
        retlw   0x00
        retlw   'L'
        retlw   0x00
        retlw   'A'
        retlw   0x00
        retlw   'B'
        retlw   0x00
        retlw   'S'
        retlw   0x00
    
; iProduct  
String2
    retlw   (String3-String2)/2
    retlw   USB_DESCRIPTOR_STRING
    
        retlw   'D'
        retlw   0x00
        retlw   'C'
        retlw   0x00
        retlw   'L'
        retlw   0x00
        retlw   ' '
        retlw   0x00
        retlw   'I'
        retlw   0x00
        retlw   '/'
        retlw   0x00
        retlw   'O'
        retlw   0x00
        retlw   ' '
        retlw   0x00
        retlw   'B'
        retlw   0x00
        retlw   'O'
        retlw   0x00
        retlw   'A'
        retlw   0x00
        retlw   'R'
        retlw   0x00
        retlw   'D'
        retlw   0x00
        retlw   ' '
        retlw   0x00
        retlw   'C'
        retlw   0x00
        retlw   'o'
        retlw   0x00
        retlw   'm'
        retlw   0x00
        retlw   'p'
        retlw   0x00
        retlw   'a'
        retlw   0x00
        retlw   'c'
        retlw   0x00
        retlw   't'
        retlw   0x00
        retlw   ' '
        retlw   0x00
        retlw   'V'
        retlw   0x00
        retlw   '1'
        retlw   0x00
        retlw   '.'
        retlw   0x00
        retlw   '0'
        retlw   0x00
        
; iInterface
String3
    retlw   (String4-String3)/2
    retlw   USB_DESCRIPTOR_STRING
    
        retlw   'd'
        retlw   0x00
        retlw   'e'
        retlw   0x00
        retlw   'v'
        retlw   0x00
        retlw   'e'
        retlw   0x00
        retlw   'l'
        retlw   0x00
        retlw   'o'
        retlw   0x00
        retlw   'p'
        retlw   0x00

; iConfiguration
String4
    retlw   (String5-String4)/2
    retlw   USB_DESCRIPTOR_STRING
        
        retlw   'P'
        retlw   0x00
        retlw   'r'
        retlw   0x00
        retlw   'o'
        retlw   0x00
        retlw   't'
        retlw   0x00
        retlw   'o'
        retlw   0x00
        retlw   'c'
        retlw   0x00
        retlw   'o'
        retlw   0x00
        retlw   'l'
        retlw   0x00
        retlw   ' '
        retlw   0x00
        retlw   'V'
        retlw   0x00
        retlw   '.'
        retlw   0x00
        retlw   ' '
        retlw   0x00
        retlw   '1'
        retlw   0x00
        retlw   '.'
        retlw   0x00
        retlw   '0'
        retlw   0x00
        
; product name 2        
String5
    retlw   (String6-String5)/2
    retlw   USB_DESCRIPTOR_STRING
        
        retlw   'C'
        retlw   0x00
        retlw   'o'
        retlw   0x00
        retlw   'm'
        retlw   0x00
        retlw   'p'
        retlw   0x00
        retlw   'a'
        retlw   0x00
        retlw   'c'
        retlw   0x00
        retlw   't'
        retlw   0x00
        retlw   ' '
        retlw   0x00
        retlw   'T'
        retlw   0x00
        retlw   'y'
        retlw   0x00
        retlw   'p'
        retlw   0x00
        retlw   'e'
        retlw   0x00
        
; iInterface        
String6
    retlw   (EndStringDescriptors-String6)/2
    retlw   USB_DESCRIPTOR_STRING
        
        retlw   'D'
        retlw   0x00
        retlw   'C'
        retlw   0x00
        retlw   'L'
        retlw   0x00
        retlw   ' '
        retlw   0x00
        retlw   'L'
        retlw   0x00
        retlw   'A'
        retlw   0x00
        retlw   'B'
        retlw   0x00
        retlw   'S'
        retlw   0x00
        retlw   '.'
        retlw   0x00
        
EndStringDescriptors

	Endasm

gen_desc_end			' End of skipped over USB assembler code
