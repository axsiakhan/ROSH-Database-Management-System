IF DB_ID(N'ROSH_DB') IS NULL CREATE DATABASE [ROSH_DB];
GO
USE [ROSH_DB];
GO

IF OBJECT_ID(N'[dbo].[Order Summary]', N'V') IS NOT NULL DROP VIEW [dbo].[Order Summary]
GO
IF OBJECT_ID(N'[dbo].[Product Stock]', N'V') IS NOT NULL DROP VIEW [dbo].[Product Stock]
GO
IF OBJECT_ID(N'[dbo].[RETURN_ITEM]', N'U') IS NOT NULL DROP TABLE [dbo].[RETURN_ITEM]
GO
IF OBJECT_ID(N'[dbo].[RETURN_REQUEST]', N'U') IS NOT NULL DROP TABLE [dbo].[RETURN_REQUEST]
GO
IF OBJECT_ID(N'[dbo].[PAYMENT]', N'U') IS NOT NULL DROP TABLE [dbo].[PAYMENT]
GO
IF OBJECT_ID(N'[dbo].[ORDER_ITEM]', N'U') IS NOT NULL DROP TABLE [dbo].[ORDER_ITEM]
GO
IF OBJECT_ID(N'[dbo].[ORDERS]', N'U') IS NOT NULL DROP TABLE [dbo].[ORDERS]
GO
IF OBJECT_ID(N'[dbo].[CART_ITEM]', N'U') IS NOT NULL DROP TABLE [dbo].[CART_ITEM]
GO
IF OBJECT_ID(N'[dbo].[CART]', N'U') IS NOT NULL DROP TABLE [dbo].[CART]
GO
IF OBJECT_ID(N'[dbo].[PRODUCT_VARIANT]', N'U') IS NOT NULL DROP TABLE [dbo].[PRODUCT_VARIANT]
GO
IF OBJECT_ID(N'[dbo].[PRODUCT]', N'U') IS NOT NULL DROP TABLE [dbo].[PRODUCT]
GO
IF OBJECT_ID(N'[dbo].[CATEGORY]', N'U') IS NOT NULL DROP TABLE [dbo].[CATEGORY]
GO
IF OBJECT_ID(N'[dbo].[ADDRESS]', N'U') IS NOT NULL DROP TABLE [dbo].[ADDRESS]
GO
IF OBJECT_ID(N'[dbo].[ADMIN]', N'U') IS NOT NULL DROP TABLE [dbo].[ADMIN]
GO
IF OBJECT_ID(N'[dbo].[CUSTOMER]', N'U') IS NOT NULL DROP TABLE [dbo].[CUSTOMER]
GO

SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[CUSTOMER](
	[CustomerID] [int] IDENTITY(1,1) NOT NULL,
	[FullName] [nvarchar](100) NOT NULL,
	[Email] [nvarchar](150) NOT NULL,
	[Phone] [varchar](20) NOT NULL,
	[PasswordHash] [char](64) NOT NULL,
	[RegisteredAt] [datetime] NOT NULL,
 CONSTRAINT [UQ_CUSTOMER_Email] UNIQUE NONCLUSTERED ([Email]),
 CONSTRAINT [PK_CUSTOMER] PRIMARY KEY CLUSTERED
(
	[CustomerID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
SET IDENTITY_INSERT [dbo].[CUSTOMER] ON
INSERT [dbo].[CUSTOMER] ([CustomerID], [FullName], [Email], [Phone], [PasswordHash], [RegisteredAt]) VALUES (1, N'Sara Ahmed', N'sara.ahmed@mail.com', N'0300-1234567', N'fdb93c7225d253b9c5c468a99cda2f4861fc3b4d0c32d05610a782d2dae0f29a', '2026-08-15T10:20:00')
INSERT [dbo].[CUSTOMER] ([CustomerID], [FullName], [Email], [Phone], [PasswordHash], [RegisteredAt]) VALUES (2, N'Hina Raza', N'hina.raza@mail.com', N'0321-2345678', N'fdb93c7225d253b9c5c468a99cda2f4861fc3b4d0c32d05610a782d2dae0f29a', '2026-08-20T16:45:00')
INSERT [dbo].[CUSTOMER] ([CustomerID], [FullName], [Email], [Phone], [PasswordHash], [RegisteredAt]) VALUES (3, N'Ayesha Khan', N'ayesha.khan@mail.com', N'0333-3456789', N'fdb93c7225d253b9c5c468a99cda2f4861fc3b4d0c32d05610a782d2dae0f29a', '2026-08-28T12:05:00')
INSERT [dbo].[CUSTOMER] ([CustomerID], [FullName], [Email], [Phone], [PasswordHash], [RegisteredAt]) VALUES (4, N'Fatima Zahra', N'fatima.zahra@mail.com', N'0345-4567890', N'fdb93c7225d253b9c5c468a99cda2f4861fc3b4d0c32d05610a782d2dae0f29a', '2026-09-02T09:30:00')
INSERT [dbo].[CUSTOMER] ([CustomerID], [FullName], [Email], [Phone], [PasswordHash], [RegisteredAt]) VALUES (5, N'Maryam Siddiqui', N'maryam.siddiqui@mail.com', N'0301-5678901', N'fdb93c7225d253b9c5c468a99cda2f4861fc3b4d0c32d05610a782d2dae0f29a', '2026-09-08T18:10:00')
INSERT [dbo].[CUSTOMER] ([CustomerID], [FullName], [Email], [Phone], [PasswordHash], [RegisteredAt]) VALUES (6, N'Zainab Hussain', N'zainab.hussain@mail.com', N'0312-6789012', N'fdb93c7225d253b9c5c468a99cda2f4861fc3b4d0c32d05610a782d2dae0f29a', '2026-09-18T14:00:00')
INSERT [dbo].[CUSTOMER] ([CustomerID], [FullName], [Email], [Phone], [PasswordHash], [RegisteredAt]) VALUES (7, N'Noor Fatima', N'noor.fatima@mail.com', N'0322-7890123', N'fdb93c7225d253b9c5c468a99cda2f4861fc3b4d0c32d05610a782d2dae0f29a', '2026-10-01T11:25:00')
INSERT [dbo].[CUSTOMER] ([CustomerID], [FullName], [Email], [Phone], [PasswordHash], [RegisteredAt]) VALUES (8, N'Iqra Malik', N'iqra.malik@mail.com', N'0334-8901234', N'fdb93c7225d253b9c5c468a99cda2f4861fc3b4d0c32d05610a782d2dae0f29a', '2026-10-12T20:40:00')
SET IDENTITY_INSERT [dbo].[CUSTOMER] OFF
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[ADMIN](
	[AdminID] [int] IDENTITY(1,1) NOT NULL,
	[FullName] [nvarchar](100) NOT NULL,
	[Email] [nvarchar](150) NOT NULL,
	[PasswordHash] [char](64) NOT NULL,
 CONSTRAINT [UQ_ADMIN_Email] UNIQUE NONCLUSTERED ([Email]),
 CONSTRAINT [PK_ADMIN] PRIMARY KEY CLUSTERED
(
	[AdminID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
SET IDENTITY_INSERT [dbo].[ADMIN] ON
INSERT [dbo].[ADMIN] ([AdminID], [FullName], [Email], [PasswordHash]) VALUES (1, N'Hira Malik', N'hira.malik@rosh.com.pk', N'bc78e58d55cde1346e68f8e5fe588dedf62fa457aa646a500a53347faff6ee24')
INSERT [dbo].[ADMIN] ([AdminID], [FullName], [Email], [PasswordHash]) VALUES (2, N'Omar Siddiqui', N'omar.siddiqui@rosh.com.pk', N'bc78e58d55cde1346e68f8e5fe588dedf62fa457aa646a500a53347faff6ee24')
SET IDENTITY_INSERT [dbo].[ADMIN] OFF
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[ADDRESS](
	[AddressID] [int] IDENTITY(1,1) NOT NULL,
	[CustomerID] [int] NOT NULL,
	[Street] [nvarchar](200) NOT NULL,
	[City] [nvarchar](80) NOT NULL,
	[Province] [nvarchar](80) NOT NULL,
	[PostalCode] [varchar](10) NOT NULL,
	[IsDefault] [bit] NOT NULL,
 CONSTRAINT [PK_ADDRESS] PRIMARY KEY CLUSTERED
(
	[AddressID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [CustomerID] ON [dbo].[ADDRESS]
(
	[CustomerID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
SET IDENTITY_INSERT [dbo].[ADDRESS] ON
INSERT [dbo].[ADDRESS] ([AddressID], [CustomerID], [Street], [City], [Province], [PostalCode], [IsDefault]) VALUES (1, 1, N'House 12, Block 5, Clifton', N'Karachi', N'Sindh', N'75600', 1)
INSERT [dbo].[ADDRESS] ([AddressID], [CustomerID], [Street], [City], [Province], [PostalCode], [IsDefault]) VALUES (2, 1, N'Flat 4B, Block 13, Gulshan-e-Iqbal', N'Karachi', N'Sindh', N'75300', 0)
INSERT [dbo].[ADDRESS] ([AddressID], [CustomerID], [Street], [City], [Province], [PostalCode], [IsDefault]) VALUES (3, 2, N'Street 7, Phase 6, DHA', N'Karachi', N'Sindh', N'75500', 1)
INSERT [dbo].[ADDRESS] ([AddressID], [CustomerID], [Street], [City], [Province], [PostalCode], [IsDefault]) VALUES (4, 3, N'House 221, Block 2, PECHS', N'Karachi', N'Sindh', N'75400', 1)
INSERT [dbo].[ADDRESS] ([AddressID], [CustomerID], [Street], [City], [Province], [PostalCode], [IsDefault]) VALUES (5, 4, N'Apartment 9, Bahadurabad', N'Karachi', N'Sindh', N'74800', 1)
INSERT [dbo].[ADDRESS] ([AddressID], [CustomerID], [Street], [City], [Province], [PostalCode], [IsDefault]) VALUES (6, 5, N'House 45, Block L, North Nazimabad', N'Karachi', N'Sindh', N'74700', 1)
INSERT [dbo].[ADDRESS] ([AddressID], [CustomerID], [Street], [City], [Province], [PostalCode], [IsDefault]) VALUES (7, 6, N'House 8, Block 3, Gulberg III', N'Lahore', N'Punjab', N'54660', 1)
INSERT [dbo].[ADDRESS] ([AddressID], [CustomerID], [Street], [City], [Province], [PostalCode], [IsDefault]) VALUES (8, 7, N'House 33, Street 12, F-8/2', N'Islamabad', N'Islamabad Capital Territory', N'44000', 1)
INSERT [dbo].[ADDRESS] ([AddressID], [CustomerID], [Street], [City], [Province], [PostalCode], [IsDefault]) VALUES (9, 8, N'House 17, Block B, Bahria Town', N'Rawalpindi', N'Punjab', N'46220', 1)
INSERT [dbo].[ADDRESS] ([AddressID], [CustomerID], [Street], [City], [Province], [PostalCode], [IsDefault]) VALUES (10, 3, N'Flat 12, Zamzama Boulevard, Clifton', N'Karachi', N'Sindh', N'75600', 0)
SET IDENTITY_INSERT [dbo].[ADDRESS] OFF
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[CATEGORY](
	[CategoryID] [int] IDENTITY(1,1) NOT NULL,
	[CategoryName] [nvarchar](80) NOT NULL,
	[Description] [nvarchar](300) NULL,
	[ImageURL] [nvarchar](500) NULL,
 CONSTRAINT [UQ_CATEGORY_Name] UNIQUE NONCLUSTERED ([CategoryName]),
 CONSTRAINT [PK_CATEGORY] PRIMARY KEY CLUSTERED
(
	[CategoryID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
SET IDENTITY_INSERT [dbo].[CATEGORY] ON
INSERT [dbo].[CATEGORY] ([CategoryID], [CategoryName], [Description]) VALUES (1, N'Abayas', N'Everyday, formal and festive abayas in modest fits and quality fabrics.')
INSERT [dbo].[CATEGORY] ([CategoryID], [CategoryName], [Description]) VALUES (2, N'Kimonos', N'Open-front kimonos designed for easy, elegant layering.')
INSERT [dbo].[CATEGORY] ([CategoryID], [CategoryName], [Description]) VALUES (3, N'Hijabs', N'Hijabs for every occasion, from everyday comfort to luxe elegance.')
INSERT [dbo].[CATEGORY] ([CategoryID], [CategoryName], [Description]) VALUES (4, N'Niqabs', N'Niqabs and hijab and niqab sets.')
INSERT [dbo].[CATEGORY] ([CategoryID], [CategoryName], [Description]) VALUES (5, N'Namaz Chadars', N'Full-coverage prayer chadars and flat namaz dupattas for comfortable salah.')
INSERT [dbo].[CATEGORY] ([CategoryID], [CategoryName], [Description]) VALUES (6, N'Prayer & Umrah', N'Prayer mats, wudhu socks and other Umrah essentials.')
INSERT [dbo].[CATEGORY] ([CategoryID], [CategoryName], [Description]) VALUES (7, N'Kids', N'Scarves and prayer wear for children.')
INSERT [dbo].[CATEGORY] ([CategoryID], [CategoryName], [Description]) VALUES (8, N'Accessories', N'Hijab caps, magnets, pins and other modest essentials.')
SET IDENTITY_INSERT [dbo].[CATEGORY] OFF
GO
UPDATE [dbo].[CATEGORY] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/collections/Untitled-1-04-150x150.png?v=1738339068' WHERE [CategoryID] = 1
UPDATE [dbo].[CATEGORY] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/black3.png?v=1773058253&width=600' WHERE [CategoryID] = 2
UPDATE [dbo].[CATEGORY] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/Hijabs.png?v=1743872442&width=360' WHERE [CategoryID] = 3
UPDATE [dbo].[CATEGORY] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/youtube_slideshow_picture_-_8.png?v=1744314565&width=360' WHERE [CategoryID] = 4
UPDATE [dbo].[CATEGORY] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/Prayer_ease_I.png?v=1743872443&width=360' WHERE [CategoryID] = 5
UPDATE [dbo].[CATEGORY] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/FullSizeRender_a2ffacf3-0c2c-450c-9a1b-2f4ca66c4a7e.webp?v=1744315619&width=360' WHERE [CategoryID] = 6
UPDATE [dbo].[CATEGORY] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/Kids.png?v=1743872442&width=360' WHERE [CategoryID] = 7
UPDATE [dbo].[CATEGORY] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/IMG_1613.jpg?v=1746749258&width=360' WHERE [CategoryID] = 8
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[PRODUCT](
	[ProductID] [int] IDENTITY(1,1) NOT NULL,
	[CategoryID] [int] NOT NULL,
	[ProductName] [nvarchar](150) NOT NULL,
	[Description] [nvarchar](500) NULL,
	[Price] [decimal](10, 2) NOT NULL,
	[IsActive] [bit] NOT NULL,
	[ImageURL] [nvarchar](500) NULL,
	[ProductURL] [nvarchar](500) NULL,
 CONSTRAINT [PK_PRODUCT] PRIMARY KEY CLUSTERED
(
	[ProductID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [CategoryID] ON [dbo].[PRODUCT]
(
	[CategoryID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [ProductName] ON [dbo].[PRODUCT]
(
	[ProductName] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
SET IDENTITY_INSERT [dbo].[PRODUCT] ON
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (1, 1, N'Rimal | Black Formal Abaya', N'Black formal abaya in smooth nida fabric with an understated, elegant finish.', 13000.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (2, 1, N'Zenia | Black Formal Abaya', N'Black formal abaya in premium nida fabric, made to order.', 16500.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (3, 1, N'Zahra | Black Sparkle Abaya', N'Black nida abaya with a subtle sparkle detail for evening wear.', 13000.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (4, 1, N'Zymal Abaya', N'Premium-line black abaya designed for timeless elegance.', 30000.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (5, 1, N'Zaira Abaya', N'Premium-line black abaya showing fine craftsmanship.', 25000.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (6, 1, N'Black Gleam Abaya', N'Black abaya in royal silk with a soft sheen. On sale (was Rs. 11,000).', 8000.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (7, 2, N'Rose Bloom | Black Formal Kimono', N'Black chiffon kimono with a graceful rose self print, made for layering.', 13000.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (8, 2, N'Aquana Silk Kimono Black', N'Silk kimono with a refined Emirati-inspired silhouette.', 15500.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (9, 3, N'Roha Diamante Hijab Black', N'Black hijab with diamante embellishment for a touch of glamour.', 2500.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (10, 3, N'Raneem Diamante Hijab Black', N'Black hijab with diamante embellishment from the signature range.', 2500.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (11, 3, N'Shabnam Diamante Hijab Black', N'Black diamante hijab, part of the signature range.', 2200.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (12, 3, N'Ameera Diamante Hijab Black', N'Luxe diamante hijab in black.', 2200.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (13, 3, N'Ameera Diamante Hijab Smoke', N'Luxe diamante hijab in smoke grey.', 2200.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (14, 3, N'Ameera Diamante Hijab Maroon', N'Luxe diamante hijab in maroon.', 2200.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (15, 3, N'Turkish Striped Printed Hijab', N'Printed hijab with a Turkish-style stripe.', 2000.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (16, 5, N'Lawn | Full Length Namaz Chadar', N'Full-length lawn prayer chadar with complete coverage.', 3800.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (17, 5, N'Zoha Namaz Dupatta (Flat Chadar)', N'Breathable flat namaz chadar for everyday use.', 3300.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (18, 5, N'Soha Namaz Dupatta (Flat Chadar)', N'Breathable flat namaz chadar for everyday use.', 3300.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (19, 5, N'Maham Namaz Dupatta (Flat Chadar)', N'Breathable flat namaz chadar for everyday use.', 3500.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (20, 5, N'Hasna Namaz Dupatta (Flat Chadar)', N'Breathable flat namaz chadar for everyday use.', 3200.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (21, 5, N'Amal Namaz Dupatta (Flat Chadar)', N'Breathable flat namaz chadar for everyday use.', 3000.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (22, 5, N'Full Length Namaz Chadar Linen', N'Full-length linen prayer chadar with complete coverage.', 3800.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (23, 8, N'Signature Hijab Magnets Rosegold & Silver', N'Metal hijab magnets that hold the scarf securely, rose gold and silver.', 700.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (24, 8, N'Signature Hijab Magnets Rosegold & Black', N'Metal hijab magnets that hold the scarf securely, rose gold and black.', 700.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (25, 8, N'Signature Hijab Magnets Gold & Silver', N'Metal hijab magnets that hold the scarf securely, gold and silver.', 700.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (26, 8, N'Tie Back Cap With Chin', N'Comfortable tie-back hijab cap with a chin strap.', 700.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (27, 8, N'Tie Back Cap With Ear Slit Black', N'Comfortable black tie-back hijab cap with ear slits.', 700.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (28, 8, N'Matte Safety Pins', N'Set of matte safety pins for hijab styling.', 700.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (29, 8, N'Matte Clip Pins Black', N'Matte clip pins to keep the hijab in place, black.', 750.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (30, 8, N'Matte Clip Pins Multi', N'Matte clip pins, assorted colours (discontinued, kept inactive for order history).', 750.0, 0)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (31, 8, N'Matte Clip Pins White', N'Matte clip pins to keep the hijab in place, white.', 750.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (32, 8, N'Essential Pin Kit Black n Beige', N'Daily hijab pin set in black and beige.', 1000.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (33, 8, N'Essential Pin Kit Black n Nude', N'Daily hijab pin set in black and nude.', 1000.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (34, 4, N'Plain Niqab Set Black', N'Black chiffon hijab and niqab set with a coordinated tie-back niqab.', 1600.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (35, 7, N'Ayzah Kids Scarf', N'Ready-to-wear stretchable kids scarf that comes with a small purse.', 1500.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (36, 7, N'Kids Prayer Mat-Eman', N'Child-size plush prayer mat with padding and anti-slip backing. On sale (was Rs. 4,000).', 2000.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (37, 6, N'Travel Janamaz-Noor', N'Lightweight, washable and waterproof travel prayer mat for work, outdoors or travelling.', 2000.0, 1)
INSERT [dbo].[PRODUCT] ([ProductID], [CategoryID], [ProductName], [Description], [Price], [IsActive]) VALUES (38, 6, N'Premium Wudhu Socks', N'Premium wudhu socks for comfort and ease during ablution.', 850.0, 1)
SET IDENTITY_INSERT [dbo].[PRODUCT] OFF
GO
UPDATE [dbo].[PRODUCT] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/preview_images/9267184bdb574cd9bbeb87f4e73395ab.thumbnail.0000000000_small.jpg?v=1787746094' WHERE [ProductID] = 1
UPDATE [dbo].[PRODUCT] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/preview_images/13f541c49cf843958c84a4102557b9de.thumbnail.0000000000_small.jpg?v=1786256860' WHERE [ProductID] = 2
UPDATE [dbo].[PRODUCT] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/preview_images/31a472ef714c48ad865ca1a8455200c3.thumbnail.0000000000_small.jpg?v=1787670762' WHERE [ProductID] = 3
UPDATE [dbo].[PRODUCT] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/preview_images/7d5c5bf180b14061873cd0b704325a28.thumbnail.0000000000_small.jpg?v=1787848734' WHERE [ProductID] = 4
UPDATE [dbo].[PRODUCT] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/preview_images/f408e2ec5abb41f48ad3994eecc76b55.thumbnail.0000000000_small.jpg?v=1787847666' WHERE [ProductID] = 5
UPDATE [dbo].[PRODUCT] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/preview_images/1cf999adf9d84a669c8a2af7d759811a.thumbnail.0000000000_small.jpg?v=1787745898' WHERE [ProductID] = 6
UPDATE [dbo].[PRODUCT] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/preview_images/d2207b6fb3724957a3d533deb532a155.thumbnail.0000000000_small.jpg?v=1784574582' WHERE [ProductID] = 7
UPDATE [dbo].[PRODUCT] SET [ImageURL] = N'https://rosh.com.pk/cdn/shop/files/black3.png?v=1773058253&width=600' WHERE [ProductID] = 8
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/zahra-sparkle-abaya-copy' WHERE [ProductID] = 1
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/zenia-abaya' WHERE [ProductID] = 2
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/rose-bloom-kimono-copy' WHERE [ProductID] = 3
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/aquana-silk-kimono-black-copy' WHERE [ProductID] = 4
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/zaira-abaya' WHERE [ProductID] = 5
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/midnight-gleam-abaya' WHERE [ProductID] = 6
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/rose-bloom-kimono' WHERE [ProductID] = 7
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/aquana-silk-kimono-copy' WHERE [ProductID] = 8
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/ameera-diamante-hijab-black-copy-1' WHERE [ProductID] = 9
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/ameera-diamante-hijab-black-copy' WHERE [ProductID] = 10
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/shabnam-diamante-hijab-black' WHERE [ProductID] = 11
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/ameera-diamante-hijab-navy-copy' WHERE [ProductID] = 12
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/ameera-diamante-hijab-smoke' WHERE [ProductID] = 13
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/diamante-allure-hijab-grey' WHERE [ProductID] = 14
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/turkish-striped-printed-hijab-2' WHERE [ProductID] = 15
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/lawn-full-length-namaz-chadar-copy' WHERE [ProductID] = 16
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/zoha-namaz-dupatta-flat-chadar' WHERE [ProductID] = 17
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/soha-namaz-dupatta-flat-chadar' WHERE [ProductID] = 18
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/maha-namaz-dupatta-flat-chadar-copy' WHERE [ProductID] = 19
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/hasna-namaz-dupatta-flat-chadar' WHERE [ProductID] = 20
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/sakinah-chadar-copy' WHERE [ProductID] = 21
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/full-length-namaz-chadar-linen-copy-12' WHERE [ProductID] = 22
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/signature-hijab-magnets-rosegold-black-copy' WHERE [ProductID] = 23
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/signature-hijab-magnets-gold-silver-copy' WHERE [ProductID] = 24
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/signature-magnets-1' WHERE [ProductID] = 25
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/bamboo-tie-back-black-copy' WHERE [ProductID] = 27
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/matte-safety-pins' WHERE [ProductID] = 28
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/matte-clip-pins-black' WHERE [ProductID] = 29
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/clip-pins-white-copy' WHERE [ProductID] = 31
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/essential-pin-kit-black-n-beige' WHERE [ProductID] = 32
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/essential-pin-kit-black-n-nude' WHERE [ProductID] = 33
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/plain-niqab-set-black' WHERE [ProductID] = 34
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/ayzah-kids-scarf-copy-20' WHERE [ProductID] = 35
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/kids-prayer-mat-eman' WHERE [ProductID] = 36
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/travel-janamaz-noor' WHERE [ProductID] = 37
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/products/premium-wudhu-socks-1' WHERE [ProductID] = 38
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/collections/hijab-caps-1' WHERE [ProductID] = 26
UPDATE [dbo].[PRODUCT] SET [ProductURL] = N'https://rosh.com.pk/collections/pins-brooches-clips' WHERE [ProductID] = 30
UPDATE P SET P.[ImageURL] = C.[ImageURL] FROM [dbo].[PRODUCT] P INNER JOIN [dbo].[CATEGORY] C ON P.[CategoryID] = C.[CategoryID] WHERE P.[ImageURL] IS NULL AND C.[ImageURL] IS NOT NULL
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[PRODUCT_VARIANT](
	[VariantID] [int] IDENTITY(1,1) NOT NULL,
	[ProductID] [int] NOT NULL,
	[Size] [varchar](20) NOT NULL,
	[StockQuantity] [int] NOT NULL,
 CONSTRAINT [UQ_PRODUCT_VARIANT_Product_Size] UNIQUE NONCLUSTERED ([ProductID], [Size]),
 CONSTRAINT [PK_PRODUCT_VARIANT] PRIMARY KEY CLUSTERED
(
	[VariantID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
SET IDENTITY_INSERT [dbo].[PRODUCT_VARIANT] ON
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (1, 1, N'52', 4)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (2, 1, N'54', 5)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (3, 1, N'56', 6)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (4, 1, N'58', 3)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (5, 2, N'52', 3)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (6, 2, N'54', 5)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (7, 2, N'56', 5)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (8, 2, N'58', 2)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (9, 3, N'52', 4)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (10, 3, N'54', 5)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (11, 3, N'56', 6)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (12, 3, N'58', 3)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (13, 4, N'52', 2)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (14, 4, N'54', 3)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (15, 4, N'56', 3)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (16, 4, N'58', 2)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (17, 5, N'52', 2)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (18, 5, N'54', 3)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (19, 5, N'56', 3)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (20, 5, N'58', 2)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (21, 6, N'52', 5)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (22, 6, N'54', 6)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (23, 6, N'56', 6)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (24, 6, N'58', 4)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (25, 7, N'Small', 3)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (26, 7, N'Medium', 4)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (27, 7, N'Large', 4)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (28, 8, N'Small', 3)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (29, 8, N'Medium', 3)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (30, 8, N'Large', 3)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (31, 9, N'Free', 19)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (32, 10, N'Free', 17)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (33, 11, N'Free', 22)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (34, 12, N'Free', 25)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (35, 13, N'Free', 18)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (36, 14, N'Free', 16)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (37, 15, N'Free', 22)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (38, 16, N'Free', 11)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (39, 17, N'Free', 13)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (40, 18, N'Free', 14)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (41, 19, N'Free', 10)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (42, 20, N'Free', 11)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (43, 21, N'Free', 15)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (44, 22, N'Free', 11)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (45, 23, N'Free', 40)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (46, 24, N'Free', 35)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (47, 25, N'Free', 36)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (48, 26, N'Free', 29)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (49, 27, N'Free', 28)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (50, 28, N'Free', 44)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (51, 29, N'Free', 30)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (52, 30, N'Free', 0)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (53, 31, N'Free', 27)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (54, 32, N'Free', 19)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (55, 33, N'Free', 20)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (56, 34, N'Free', 15)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (57, 35, N'Free', 20)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (58, 36, N'Free', 12)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (59, 37, N'Free', 18)
INSERT [dbo].[PRODUCT_VARIANT] ([VariantID], [ProductID], [Size], [StockQuantity]) VALUES (60, 38, N'Free', 25)
SET IDENTITY_INSERT [dbo].[PRODUCT_VARIANT] OFF
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[CART](
	[CartID] [int] IDENTITY(1,1) NOT NULL,
	[CustomerID] [int] NOT NULL,
	[CreatedAt] [datetime] NOT NULL,
 CONSTRAINT [UQ_CART_Customer] UNIQUE NONCLUSTERED ([CustomerID]),
 CONSTRAINT [PK_CART] PRIMARY KEY CLUSTERED
(
	[CartID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
SET IDENTITY_INSERT [dbo].[CART] ON
INSERT [dbo].[CART] ([CartID], [CustomerID], [CreatedAt]) VALUES (1, 1, '2026-08-15T10:20:00')
INSERT [dbo].[CART] ([CartID], [CustomerID], [CreatedAt]) VALUES (2, 2, '2026-08-20T16:45:00')
INSERT [dbo].[CART] ([CartID], [CustomerID], [CreatedAt]) VALUES (3, 3, '2026-08-28T12:05:00')
INSERT [dbo].[CART] ([CartID], [CustomerID], [CreatedAt]) VALUES (4, 4, '2026-09-02T09:30:00')
INSERT [dbo].[CART] ([CartID], [CustomerID], [CreatedAt]) VALUES (5, 5, '2026-09-08T18:10:00')
INSERT [dbo].[CART] ([CartID], [CustomerID], [CreatedAt]) VALUES (6, 6, '2026-09-18T14:00:00')
INSERT [dbo].[CART] ([CartID], [CustomerID], [CreatedAt]) VALUES (7, 7, '2026-10-01T11:25:00')
INSERT [dbo].[CART] ([CartID], [CustomerID], [CreatedAt]) VALUES (8, 8, '2026-10-12T20:40:00')
SET IDENTITY_INSERT [dbo].[CART] OFF
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[CART_ITEM](
	[CartID] [int] NOT NULL,
	[VariantID] [int] NOT NULL,
	[AddedAt] [datetime] NOT NULL,
	[Quantity] [int] NOT NULL,
 CONSTRAINT [PK_CART_ITEM] PRIMARY KEY CLUSTERED
(
	[CartID] ASC,
	[VariantID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [VariantID] ON [dbo].[CART_ITEM]
(
	[VariantID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
INSERT [dbo].[CART_ITEM] ([CartID], [VariantID], [AddedAt], [Quantity]) VALUES (1, 11, '2026-11-05T21:10:00', 1)
INSERT [dbo].[CART_ITEM] ([CartID], [VariantID], [AddedAt], [Quantity]) VALUES (1, 34, '2026-11-05T21:12:00', 1)
INSERT [dbo].[CART_ITEM] ([CartID], [VariantID], [AddedAt], [Quantity]) VALUES (3, 46, '2026-11-03T13:40:00', 1)
INSERT [dbo].[CART_ITEM] ([CartID], [VariantID], [AddedAt], [Quantity]) VALUES (4, 6, '2026-10-30T19:25:00', 1)
INSERT [dbo].[CART_ITEM] ([CartID], [VariantID], [AddedAt], [Quantity]) VALUES (6, 43, '2026-11-02T10:05:00', 2)
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[ORDERS](
	[OrderID] [int] IDENTITY(1001,1) NOT NULL,
	[CustomerID] [int] NOT NULL,
	[AddressID] [int] NOT NULL,
	[OrderDate] [datetime] NOT NULL,
	[Status] [varchar](20) NOT NULL,
	[TotalAmount] [decimal](12, 2) NOT NULL,
	[AdminID] [int] NULL,
 CONSTRAINT [PK_ORDERS] PRIMARY KEY CLUSTERED
(
	[OrderID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [CustomerID] ON [dbo].[ORDERS]
(
	[CustomerID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [AddressID] ON [dbo].[ORDERS]
(
	[AddressID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [AdminID] ON [dbo].[ORDERS]
(
	[AdminID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [OrderDate] ON [dbo].[ORDERS]
(
	[OrderDate] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [Status] ON [dbo].[ORDERS]
(
	[Status] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
SET IDENTITY_INSERT [dbo].[ORDERS] ON
INSERT [dbo].[ORDERS] ([OrderID], [CustomerID], [AddressID], [OrderDate], [Status], [TotalAmount], [AdminID]) VALUES (1001, 1, 1, '2026-09-05T14:30:00', N'Delivered', 14400.0, 1)
INSERT [dbo].[ORDERS] ([OrderID], [CustomerID], [AddressID], [OrderDate], [Status], [TotalAmount], [AdminID]) VALUES (1002, 2, 3, '2026-09-12T11:15:00', N'Delivered', 5100.0, 2)
INSERT [dbo].[ORDERS] ([OrderID], [CustomerID], [AddressID], [OrderDate], [Status], [TotalAmount], [AdminID]) VALUES (1003, 3, 4, '2026-09-20T17:50:00', N'Delivered', 7100.0, 1)
INSERT [dbo].[ORDERS] ([OrderID], [CustomerID], [AddressID], [OrderDate], [Status], [TotalAmount], [AdminID]) VALUES (1004, 4, 5, '2026-10-02T09:20:00', N'Cancelled', 16500.0, 2)
INSERT [dbo].[ORDERS] ([OrderID], [CustomerID], [AddressID], [OrderDate], [Status], [TotalAmount], [AdminID]) VALUES (1005, 5, 6, '2026-10-10T20:05:00', N'Delivered', 9500.0, 1)
INSERT [dbo].[ORDERS] ([OrderID], [CustomerID], [AddressID], [OrderDate], [Status], [TotalAmount], [AdminID]) VALUES (1006, 6, 7, '2026-10-15T12:35:00', N'Shipped', 15500.0, 2)
INSERT [dbo].[ORDERS] ([OrderID], [CustomerID], [AddressID], [OrderDate], [Status], [TotalAmount], [AdminID]) VALUES (1007, 7, 8, '2026-10-22T15:00:00', N'Processing', 8200.0, 1)
INSERT [dbo].[ORDERS] ([OrderID], [CustomerID], [AddressID], [OrderDate], [Status], [TotalAmount], [AdminID]) VALUES (1008, 8, 9, '2026-10-28T18:45:00', N'Pending', 25000.0, NULL)
INSERT [dbo].[ORDERS] ([OrderID], [CustomerID], [AddressID], [OrderDate], [Status], [TotalAmount], [AdminID]) VALUES (1009, 1, 2, '2026-11-01T10:10:00', N'Pending', 5700.0, NULL)
INSERT [dbo].[ORDERS] ([OrderID], [CustomerID], [AddressID], [OrderDate], [Status], [TotalAmount], [AdminID]) VALUES (1010, 2, 3, '2026-11-04T13:25:00', N'Processing', 13000.0, 2)
SET IDENTITY_INSERT [dbo].[ORDERS] OFF
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[ORDER_ITEM](
	[OrderItemID] [int] IDENTITY(1,1) NOT NULL,
	[OrderID] [int] NOT NULL,
	[VariantID] [int] NOT NULL,
	[Quantity] [int] NOT NULL,
	[UnitPrice] [decimal](10, 2) NOT NULL,
 CONSTRAINT [PK_ORDER_ITEM] PRIMARY KEY CLUSTERED
(
	[OrderItemID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [OrderID] ON [dbo].[ORDER_ITEM]
(
	[OrderID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [VariantID] ON [dbo].[ORDER_ITEM]
(
	[VariantID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
SET IDENTITY_INSERT [dbo].[ORDER_ITEM] ON
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (1, 1001, 2, 1, 13000.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (2, 1001, 47, 2, 700.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (3, 1002, 35, 2, 2200.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (4, 1002, 48, 1, 700.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (5, 1003, 39, 1, 3300.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (6, 1003, 38, 1, 3800.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (7, 1004, 7, 1, 16500.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (8, 1005, 21, 1, 8000.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (9, 1005, 51, 2, 750.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (10, 1006, 29, 1, 15500.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (11, 1007, 54, 1, 1000.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (12, 1007, 42, 1, 3200.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (13, 1007, 37, 2, 2000.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (14, 1008, 18, 1, 25000.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (15, 1009, 31, 1, 2500.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (16, 1009, 32, 1, 2500.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (17, 1009, 50, 1, 700.0)
INSERT [dbo].[ORDER_ITEM] ([OrderItemID], [OrderID], [VariantID], [Quantity], [UnitPrice]) VALUES (18, 1010, 26, 1, 13000.0)
SET IDENTITY_INSERT [dbo].[ORDER_ITEM] OFF
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[PAYMENT](
	[PaymentID] [int] IDENTITY(1,1) NOT NULL,
	[OrderID] [int] NOT NULL,
	[Method] [varchar](20) NOT NULL,
	[PaymentStatus] [varchar](20) NOT NULL,
	[PaidAt] [datetime] NULL,
 CONSTRAINT [UQ_PAYMENT_Order] UNIQUE NONCLUSTERED ([OrderID]),
 CONSTRAINT [PK_PAYMENT] PRIMARY KEY CLUSTERED
(
	[PaymentID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
SET IDENTITY_INSERT [dbo].[PAYMENT] ON
INSERT [dbo].[PAYMENT] ([PaymentID], [OrderID], [Method], [PaymentStatus], [PaidAt]) VALUES (1, 1001, N'Online', N'Paid', '2026-09-05T14:32:00')
INSERT [dbo].[PAYMENT] ([PaymentID], [OrderID], [Method], [PaymentStatus], [PaidAt]) VALUES (2, 1002, N'Cash on Delivery', N'Paid', '2026-09-16T16:00:00')
INSERT [dbo].[PAYMENT] ([PaymentID], [OrderID], [Method], [PaymentStatus], [PaidAt]) VALUES (3, 1003, N'Online', N'Paid', '2026-09-20T17:52:00')
INSERT [dbo].[PAYMENT] ([PaymentID], [OrderID], [Method], [PaymentStatus], [PaidAt]) VALUES (4, 1004, N'Cash on Delivery', N'Pending', NULL)
INSERT [dbo].[PAYMENT] ([PaymentID], [OrderID], [Method], [PaymentStatus], [PaidAt]) VALUES (5, 1005, N'Online', N'Refunded', '2026-10-10T20:07:00')
INSERT [dbo].[PAYMENT] ([PaymentID], [OrderID], [Method], [PaymentStatus], [PaidAt]) VALUES (6, 1006, N'Cash on Delivery', N'Pending', NULL)
INSERT [dbo].[PAYMENT] ([PaymentID], [OrderID], [Method], [PaymentStatus], [PaidAt]) VALUES (7, 1007, N'Online', N'Paid', '2026-10-22T15:03:00')
INSERT [dbo].[PAYMENT] ([PaymentID], [OrderID], [Method], [PaymentStatus], [PaidAt]) VALUES (8, 1008, N'Cash on Delivery', N'Pending', NULL)
INSERT [dbo].[PAYMENT] ([PaymentID], [OrderID], [Method], [PaymentStatus], [PaidAt]) VALUES (9, 1009, N'Cash on Delivery', N'Pending', NULL)
INSERT [dbo].[PAYMENT] ([PaymentID], [OrderID], [Method], [PaymentStatus], [PaidAt]) VALUES (10, 1010, N'Online', N'Paid', '2026-11-04T13:27:00')
SET IDENTITY_INSERT [dbo].[PAYMENT] OFF
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[RETURN_REQUEST](
	[ReturnID] [int] IDENTITY(1,1) NOT NULL,
	[OrderID] [int] NOT NULL,
	[CustomerID] [int] NOT NULL,
	[Reason] [nvarchar](300) NOT NULL,
	[RequestDate] [datetime] NOT NULL,
	[Status] [varchar](20) NOT NULL,
	[ProcessedDate] [datetime] NULL,
	[AdminID] [int] NULL,
 CONSTRAINT [PK_RETURN_REQUEST] PRIMARY KEY CLUSTERED
(
	[ReturnID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [OrderID] ON [dbo].[RETURN_REQUEST]
(
	[OrderID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [CustomerID] ON [dbo].[RETURN_REQUEST]
(
	[CustomerID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [AdminID] ON [dbo].[RETURN_REQUEST]
(
	[AdminID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
SET IDENTITY_INSERT [dbo].[RETURN_REQUEST] ON
INSERT [dbo].[RETURN_REQUEST] ([ReturnID], [OrderID], [CustomerID], [Reason], [RequestDate], [Status], [ProcessedDate], [AdminID]) VALUES (1, 1001, 1, N'Hijab magnets were too weak', '2026-09-10T12:00:00', N'Rejected', '2026-09-12T10:30:00', 2)
INSERT [dbo].[RETURN_REQUEST] ([ReturnID], [OrderID], [CustomerID], [Reason], [RequestDate], [Status], [ProcessedDate], [AdminID]) VALUES (2, 1001, 1, N'Abaya fit is too loose', '2026-09-25T19:15:00', N'Requested', NULL, NULL)
INSERT [dbo].[RETURN_REQUEST] ([ReturnID], [OrderID], [CustomerID], [Reason], [RequestDate], [Status], [ProcessedDate], [AdminID]) VALUES (3, 1003, 3, N'Colour looks different from the photo', '2026-09-28T09:40:00', N'Requested', NULL, NULL)
INSERT [dbo].[RETURN_REQUEST] ([ReturnID], [OrderID], [CustomerID], [Reason], [RequestDate], [Status], [ProcessedDate], [AdminID]) VALUES (4, 1005, 5, N'Size too small', '2026-10-18T16:20:00', N'Approved', '2026-10-20T11:00:00', 1)
SET IDENTITY_INSERT [dbo].[RETURN_REQUEST] OFF
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[RETURN_ITEM](
	[ReturnID] [int] NOT NULL,
	[OrderItemID] [int] NOT NULL,
	[Quantity] [int] NOT NULL,
 CONSTRAINT [PK_RETURN_ITEM] PRIMARY KEY CLUSTERED
(
	[ReturnID] ASC,
	[OrderItemID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]
GO
CREATE NONCLUSTERED INDEX [OrderItemID] ON [dbo].[RETURN_ITEM]
(
	[OrderItemID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
GO
INSERT [dbo].[RETURN_ITEM] ([ReturnID], [OrderItemID], [Quantity]) VALUES (1, 2, 1)
INSERT [dbo].[RETURN_ITEM] ([ReturnID], [OrderItemID], [Quantity]) VALUES (2, 1, 1)
INSERT [dbo].[RETURN_ITEM] ([ReturnID], [OrderItemID], [Quantity]) VALUES (3, 5, 1)
INSERT [dbo].[RETURN_ITEM] ([ReturnID], [OrderItemID], [Quantity]) VALUES (4, 8, 1)
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
create view [dbo].[Order Summary] AS
SELECT ORDERS.OrderID, ORDERS.OrderDate, ORDERS.Status, ORDERS.TotalAmount,
	CUSTOMER.FullName AS CustomerName, ADDRESS.City, PAYMENT.Method, PAYMENT.PaymentStatus
FROM ORDERS INNER JOIN CUSTOMER ON ORDERS.CustomerID = CUSTOMER.CustomerID
	INNER JOIN ADDRESS ON ORDERS.AddressID = ADDRESS.AddressID
	INNER JOIN PAYMENT ON ORDERS.OrderID = PAYMENT.OrderID
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
create view [dbo].[Product Stock] AS
SELECT CATEGORY.CategoryName, PRODUCT.ProductName, PRODUCT_VARIANT.Size, PRODUCT_VARIANT.StockQuantity, PRODUCT.IsActive, PRODUCT.Price, PRODUCT.ImageURL, PRODUCT.ProductURL
FROM CATEGORY INNER JOIN PRODUCT ON CATEGORY.CategoryID = PRODUCT.CategoryID
	INNER JOIN PRODUCT_VARIANT ON PRODUCT.ProductID = PRODUCT_VARIANT.ProductID
GO
ALTER TABLE [dbo].[CUSTOMER] ADD  CONSTRAINT [DF_CUSTOMER_RegisteredAt]  DEFAULT (GETDATE()) FOR [RegisteredAt]
GO
ALTER TABLE [dbo].[ADDRESS] ADD  CONSTRAINT [DF_ADDRESS_IsDefault]  DEFAULT (0) FOR [IsDefault]
GO
ALTER TABLE [dbo].[PRODUCT] ADD  CONSTRAINT [DF_PRODUCT_IsActive]  DEFAULT (1) FOR [IsActive]
GO
ALTER TABLE [dbo].[PRODUCT_VARIANT] ADD  CONSTRAINT [DF_PRODUCT_VARIANT_StockQuantity]  DEFAULT (0) FOR [StockQuantity]
GO
ALTER TABLE [dbo].[CART] ADD  CONSTRAINT [DF_CART_CreatedAt]  DEFAULT (GETDATE()) FOR [CreatedAt]
GO
ALTER TABLE [dbo].[CART_ITEM] ADD  CONSTRAINT [DF_CART_ITEM_AddedAt]  DEFAULT (GETDATE()) FOR [AddedAt]
GO
ALTER TABLE [dbo].[ORDERS] ADD  CONSTRAINT [DF_ORDERS_OrderDate]  DEFAULT (GETDATE()) FOR [OrderDate]
GO
ALTER TABLE [dbo].[ORDERS] ADD  CONSTRAINT [DF_ORDERS_Status]  DEFAULT ('Pending') FOR [Status]
GO
ALTER TABLE [dbo].[ORDERS] ADD  CONSTRAINT [DF_ORDERS_TotalAmount]  DEFAULT (0) FOR [TotalAmount]
GO
ALTER TABLE [dbo].[PAYMENT] ADD  CONSTRAINT [DF_PAYMENT_PaymentStatus]  DEFAULT ('Pending') FOR [PaymentStatus]
GO
ALTER TABLE [dbo].[RETURN_REQUEST] ADD  CONSTRAINT [DF_RETURN_REQUEST_RequestDate]  DEFAULT (GETDATE()) FOR [RequestDate]
GO
ALTER TABLE [dbo].[RETURN_REQUEST] ADD  CONSTRAINT [DF_RETURN_REQUEST_Status]  DEFAULT ('Requested') FOR [Status]
GO
ALTER TABLE [dbo].[PRODUCT]  WITH CHECK ADD  CONSTRAINT [CK_PRODUCT_Price] CHECK  (([Price] >= 0))
GO
ALTER TABLE [dbo].[PRODUCT] CHECK CONSTRAINT [CK_PRODUCT_Price]
GO
ALTER TABLE [dbo].[PRODUCT_VARIANT]  WITH CHECK ADD  CONSTRAINT [CK_PRODUCT_VARIANT_Stock] CHECK  (([StockQuantity] >= 0))
GO
ALTER TABLE [dbo].[PRODUCT_VARIANT] CHECK CONSTRAINT [CK_PRODUCT_VARIANT_Stock]
GO
ALTER TABLE [dbo].[CART_ITEM]  WITH CHECK ADD  CONSTRAINT [CK_CART_ITEM_Quantity] CHECK  (([Quantity] > 0))
GO
ALTER TABLE [dbo].[CART_ITEM] CHECK CONSTRAINT [CK_CART_ITEM_Quantity]
GO
ALTER TABLE [dbo].[ORDERS]  WITH CHECK ADD  CONSTRAINT [CK_ORDERS_Status] CHECK  (([Status] IN ('Pending','Processing','Shipped','Delivered','Cancelled')))
GO
ALTER TABLE [dbo].[ORDERS] CHECK CONSTRAINT [CK_ORDERS_Status]
GO
ALTER TABLE [dbo].[ORDERS]  WITH CHECK ADD  CONSTRAINT [CK_ORDERS_TotalAmount] CHECK  (([TotalAmount] >= 0))
GO
ALTER TABLE [dbo].[ORDERS] CHECK CONSTRAINT [CK_ORDERS_TotalAmount]
GO
ALTER TABLE [dbo].[ORDER_ITEM]  WITH CHECK ADD  CONSTRAINT [CK_ORDER_ITEM_Quantity] CHECK  (([Quantity] > 0))
GO
ALTER TABLE [dbo].[ORDER_ITEM] CHECK CONSTRAINT [CK_ORDER_ITEM_Quantity]
GO
ALTER TABLE [dbo].[ORDER_ITEM]  WITH CHECK ADD  CONSTRAINT [CK_ORDER_ITEM_UnitPrice] CHECK  (([UnitPrice] >= 0))
GO
ALTER TABLE [dbo].[ORDER_ITEM] CHECK CONSTRAINT [CK_ORDER_ITEM_UnitPrice]
GO
ALTER TABLE [dbo].[PAYMENT]  WITH CHECK ADD  CONSTRAINT [CK_PAYMENT_Method] CHECK  (([Method] IN ('Cash on Delivery','Online')))
GO
ALTER TABLE [dbo].[PAYMENT] CHECK CONSTRAINT [CK_PAYMENT_Method]
GO
ALTER TABLE [dbo].[PAYMENT]  WITH CHECK ADD  CONSTRAINT [CK_PAYMENT_Status] CHECK  (([PaymentStatus] IN ('Pending','Paid','Refunded')))
GO
ALTER TABLE [dbo].[PAYMENT] CHECK CONSTRAINT [CK_PAYMENT_Status]
GO
ALTER TABLE [dbo].[RETURN_REQUEST]  WITH CHECK ADD  CONSTRAINT [CK_RETURN_REQUEST_Status] CHECK  (([Status] IN ('Requested','Approved','Rejected')))
GO
ALTER TABLE [dbo].[RETURN_REQUEST] CHECK CONSTRAINT [CK_RETURN_REQUEST_Status]
GO
ALTER TABLE [dbo].[RETURN_REQUEST]  WITH CHECK ADD  CONSTRAINT [CK_RETURN_REQUEST_ProcessedDate] CHECK  (([ProcessedDate] IS NULL OR [ProcessedDate] >= [RequestDate]))
GO
ALTER TABLE [dbo].[RETURN_REQUEST] CHECK CONSTRAINT [CK_RETURN_REQUEST_ProcessedDate]
GO
ALTER TABLE [dbo].[RETURN_ITEM]  WITH CHECK ADD  CONSTRAINT [CK_RETURN_ITEM_Quantity] CHECK  (([Quantity] > 0))
GO
ALTER TABLE [dbo].[RETURN_ITEM] CHECK CONSTRAINT [CK_RETURN_ITEM_Quantity]
GO
ALTER TABLE [dbo].[ADDRESS]  WITH CHECK ADD  CONSTRAINT [FK_ADDRESS_CUSTOMER] FOREIGN KEY([CustomerID])
REFERENCES [dbo].[CUSTOMER] ([CustomerID])
GO
ALTER TABLE [dbo].[ADDRESS] CHECK CONSTRAINT [FK_ADDRESS_CUSTOMER]
GO
ALTER TABLE [dbo].[PRODUCT]  WITH CHECK ADD  CONSTRAINT [FK_PRODUCT_CATEGORY] FOREIGN KEY([CategoryID])
REFERENCES [dbo].[CATEGORY] ([CategoryID])
GO
ALTER TABLE [dbo].[PRODUCT] CHECK CONSTRAINT [FK_PRODUCT_CATEGORY]
GO
ALTER TABLE [dbo].[PRODUCT_VARIANT]  WITH CHECK ADD  CONSTRAINT [FK_PRODUCT_VARIANT_PRODUCT] FOREIGN KEY([ProductID])
REFERENCES [dbo].[PRODUCT] ([ProductID])
GO
ALTER TABLE [dbo].[PRODUCT_VARIANT] CHECK CONSTRAINT [FK_PRODUCT_VARIANT_PRODUCT]
GO
ALTER TABLE [dbo].[CART]  WITH CHECK ADD  CONSTRAINT [FK_CART_CUSTOMER] FOREIGN KEY([CustomerID])
REFERENCES [dbo].[CUSTOMER] ([CustomerID])
GO
ALTER TABLE [dbo].[CART] CHECK CONSTRAINT [FK_CART_CUSTOMER]
GO
ALTER TABLE [dbo].[CART_ITEM]  WITH CHECK ADD  CONSTRAINT [FK_CART_ITEM_CART] FOREIGN KEY([CartID])
REFERENCES [dbo].[CART] ([CartID]) ON DELETE CASCADE
GO
ALTER TABLE [dbo].[CART_ITEM] CHECK CONSTRAINT [FK_CART_ITEM_CART]
GO
ALTER TABLE [dbo].[CART_ITEM]  WITH CHECK ADD  CONSTRAINT [FK_CART_ITEM_PRODUCT_VARIANT] FOREIGN KEY([VariantID])
REFERENCES [dbo].[PRODUCT_VARIANT] ([VariantID])
GO
ALTER TABLE [dbo].[CART_ITEM] CHECK CONSTRAINT [FK_CART_ITEM_PRODUCT_VARIANT]
GO
ALTER TABLE [dbo].[ORDERS]  WITH CHECK ADD  CONSTRAINT [FK_ORDERS_CUSTOMER] FOREIGN KEY([CustomerID])
REFERENCES [dbo].[CUSTOMER] ([CustomerID])
GO
ALTER TABLE [dbo].[ORDERS] CHECK CONSTRAINT [FK_ORDERS_CUSTOMER]
GO
ALTER TABLE [dbo].[ORDERS]  WITH CHECK ADD  CONSTRAINT [FK_ORDERS_ADDRESS] FOREIGN KEY([AddressID])
REFERENCES [dbo].[ADDRESS] ([AddressID])
GO
ALTER TABLE [dbo].[ORDERS] CHECK CONSTRAINT [FK_ORDERS_ADDRESS]
GO
ALTER TABLE [dbo].[ORDERS]  WITH CHECK ADD  CONSTRAINT [FK_ORDERS_ADMIN] FOREIGN KEY([AdminID])
REFERENCES [dbo].[ADMIN] ([AdminID])
GO
ALTER TABLE [dbo].[ORDERS] CHECK CONSTRAINT [FK_ORDERS_ADMIN]
GO
ALTER TABLE [dbo].[ORDER_ITEM]  WITH CHECK ADD  CONSTRAINT [FK_ORDER_ITEM_ORDERS] FOREIGN KEY([OrderID])
REFERENCES [dbo].[ORDERS] ([OrderID])
GO
ALTER TABLE [dbo].[ORDER_ITEM] CHECK CONSTRAINT [FK_ORDER_ITEM_ORDERS]
GO
ALTER TABLE [dbo].[ORDER_ITEM]  WITH CHECK ADD  CONSTRAINT [FK_ORDER_ITEM_PRODUCT_VARIANT] FOREIGN KEY([VariantID])
REFERENCES [dbo].[PRODUCT_VARIANT] ([VariantID])
GO
ALTER TABLE [dbo].[ORDER_ITEM] CHECK CONSTRAINT [FK_ORDER_ITEM_PRODUCT_VARIANT]
GO
ALTER TABLE [dbo].[PAYMENT]  WITH CHECK ADD  CONSTRAINT [FK_PAYMENT_ORDERS] FOREIGN KEY([OrderID])
REFERENCES [dbo].[ORDERS] ([OrderID])
GO
ALTER TABLE [dbo].[PAYMENT] CHECK CONSTRAINT [FK_PAYMENT_ORDERS]
GO
ALTER TABLE [dbo].[RETURN_REQUEST]  WITH CHECK ADD  CONSTRAINT [FK_RETURN_REQUEST_ORDERS] FOREIGN KEY([OrderID])
REFERENCES [dbo].[ORDERS] ([OrderID])
GO
ALTER TABLE [dbo].[RETURN_REQUEST] CHECK CONSTRAINT [FK_RETURN_REQUEST_ORDERS]
GO
ALTER TABLE [dbo].[RETURN_REQUEST]  WITH CHECK ADD  CONSTRAINT [FK_RETURN_REQUEST_CUSTOMER] FOREIGN KEY([CustomerID])
REFERENCES [dbo].[CUSTOMER] ([CustomerID])
GO
ALTER TABLE [dbo].[RETURN_REQUEST] CHECK CONSTRAINT [FK_RETURN_REQUEST_CUSTOMER]
GO
ALTER TABLE [dbo].[RETURN_REQUEST]  WITH CHECK ADD  CONSTRAINT [FK_RETURN_REQUEST_ADMIN] FOREIGN KEY([AdminID])
REFERENCES [dbo].[ADMIN] ([AdminID])
GO
ALTER TABLE [dbo].[RETURN_REQUEST] CHECK CONSTRAINT [FK_RETURN_REQUEST_ADMIN]
GO
ALTER TABLE [dbo].[RETURN_ITEM]  WITH CHECK ADD  CONSTRAINT [FK_RETURN_ITEM_RETURN_REQUEST] FOREIGN KEY([ReturnID])
REFERENCES [dbo].[RETURN_REQUEST] ([ReturnID]) ON DELETE CASCADE
GO
ALTER TABLE [dbo].[RETURN_ITEM] CHECK CONSTRAINT [FK_RETURN_ITEM_RETURN_REQUEST]
GO
ALTER TABLE [dbo].[RETURN_ITEM]  WITH CHECK ADD  CONSTRAINT [FK_RETURN_ITEM_ORDER_ITEM] FOREIGN KEY([OrderItemID])
REFERENCES [dbo].[ORDER_ITEM] ([OrderItemID])
GO
ALTER TABLE [dbo].[RETURN_ITEM] CHECK CONSTRAINT [FK_RETURN_ITEM_ORDER_ITEM]
GO
