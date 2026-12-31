CREATE TABLE internal.retail.`DimAccount` (
  `AccountKey` int NOT NULL,
  `ParentAccountKey` double NULL,
  `AccountName` text NOT NULL,
  `AccountDescription` text NOT NULL,
  `AccountType` text NOT NULL,
  `ValueType` text NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`AccountKey`)
DISTRIBUTED BY HASH(`AccountKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimChannel` (
  `ChannelKey` int NOT NULL,
  `ChannelName` text NOT NULL,
  `ChannelDescription` text NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`ChannelKey`)
DISTRIBUTED BY HASH(`ChannelKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimCurrency` (
  `CurrencyKey` int NOT NULL,
  `CurrencyName` text NOT NULL,
  `CurrencyDescription` text NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`CurrencyKey`)
DISTRIBUTED BY HASH(`CurrencyKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimCustomer` (
  `RowNum` int NOT NULL,
  `CustomerKey` int NOT NULL,
  `GeographyKey` int NOT NULL,
  `FirstName` text NOT NULL,
  `LastName` text NOT NULL,
  `BirthDate` text NULL,
  `MaritalStatus` text NULL,
  `Gender` text NULL,
  `YearlyIncome` double NULL,
  `TotalChildren` double NULL,
  `NumberChildrenAtHome` double NULL,
  `Education` text NULL,
  `Occupation` text NULL,
  `HouseOwnerFlag` double NULL,
  `NumberCarsOwned` double NULL
) ENGINE=OLAP
DUPLICATE KEY(`RowNum`)
DISTRIBUTED BY HASH(`RowNum`) BUCKETS 1;

CREATE TABLE internal.retail.`DimDate` (
  `DateKey` date NOT NULL,
  `CalendarYear` int NOT NULL,
  `CalendarYearLabel` text NOT NULL,
  `CalendarHalfYearLabel` text NOT NULL,
  `CalendarQuarterLabel` text NOT NULL,
  `CalendarMonthLabel` text NOT NULL,
  `CalendarWeekLabel` text NOT NULL,
  `CalendarDayOfWeekLabel` text NOT NULL,
  `FiscalYear` int NOT NULL,
  `FiscalYearLabel` text NOT NULL,
  `FiscalHalfYearLabel` text NOT NULL,
  `FiscalQuarterLabel` text NOT NULL,
  `FiscalMonthLabel` text NOT NULL,
  `IsWorkDay` text NOT NULL,
  `IsHoliday` text NOT NULL,
  `EuropeSeason` text NOT NULL,
  `NorthAmericaSeason` text NOT NULL,
  `AsiaSeason` text NOT NULL,
  `MonthNumber` int NOT NULL,
  `CalendarDayOfWeekNumber` int NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`DateKey`)
DISTRIBUTED BY HASH(`DateKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimEmployee` (
  `EmployeeKey` int NOT NULL,
  `ParentEmployeeKey` double NULL,
  `FirstName` text NOT NULL,
  `LastName` text NOT NULL,
  `Title` text NULL,
  `HireDate` text NULL,
  `BirthDate` text NULL,
  `EmailAddress` text NULL,
  `Phone` text NULL,
  `EmergencyContactName` text NULL,
  `EmergencyContactPhone` text NULL,
  `Gender` text NULL,
  `PayFrequency` text NULL,
  `BaseRate` double NULL,
  `VacationHours` double NULL,
  `DepartmentName` text NULL,
  `StartDate` text NULL,
  `Status` text NULL,
  `SalaryStatus` text NULL,
  `IsSalesPerson` text NULL,
  `IsMarried` text NULL
) ENGINE=OLAP
DUPLICATE KEY(`EmployeeKey`)
DISTRIBUTED BY HASH(`EmployeeKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimEntity` (
  `EntityKey` int NOT NULL,
  `ParentEntityKey` double NULL,
  `ParentEntityLabel` text NULL,
  `EntityName` text NOT NULL,
  `EntityDescription` text NULL,
  `EntityType` text NULL,
  `StartDate` text NULL,
  `Status` text NULL
) ENGINE=OLAP
DUPLICATE KEY(`EntityKey`)
DISTRIBUTED BY HASH(`EntityKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimGeography` (
  `GeographyKey` int NOT NULL,
  `GeographyType` text NOT NULL,
  `ContinentName` text NOT NULL,
  `CityName` text NULL,
  `StateProvinceName` text NULL,
  `RegionCountryName` text NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`GeographyKey`)
DISTRIBUTED BY HASH(`GeographyKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimMachine` (
  `MachineKey` int NOT NULL,
  `StoreKey` int NOT NULL,
  `MachineType` text NOT NULL,
  `MachineName` text NOT NULL,
  `MachineDescription` text NULL,
  `VendorName` text NULL,
  `MachineOS` text NULL,
  `MachineSource` text NULL,
  `MachineHardware` text NULL,
  `MachineSoftware` text NULL,
  `Status` text NULL,
  `ServiceStartDate` text NULL,
  `DecommissionDate` text NULL,
  `LastModifiedDate` text NULL
) ENGINE=OLAP
DUPLICATE KEY(`MachineKey`)
DISTRIBUTED BY HASH(`MachineKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimOutage` (
  `OutageKey` int NOT NULL,
  `OutageName` text NOT NULL,
  `OutageType` text NOT NULL,
  `OutageTypeDescription` text NULL,
  `OutageSubType` text NULL
) ENGINE=OLAP
DUPLICATE KEY(`OutageKey`)
DISTRIBUTED BY HASH(`OutageKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimProduct` (
  `ProductKey` int NOT NULL,
  `ProductName` text NOT NULL,
  `ProductDescription` text NULL,
  `ProductSubcategoryKey` double NULL,
  `Manufacturer` text NULL,
  `BrandName` text NULL,
  `ClassID` double NULL,
  `ClassName` text NULL,
  `StyleID` double NULL,
  `StyleName` text NULL,
  `ColorID` double NULL,
  `ColorName` text NULL,
  `Weight` double NULL,
  `WeightUnitMeasureID` text NULL,
  `UnitOfMeasureID` double NULL,
  `UnitOfMeasureName` text NULL,
  `StockTypeID` double NULL,
  `StockTypeName` text NULL,
  `UnitCost` double NULL,
  `UnitPrice` double NULL,
  `AvailableForSaleDate` text NULL,
  `Status` text NULL
) ENGINE=OLAP
DUPLICATE KEY(`ProductKey`)
DISTRIBUTED BY HASH(`ProductKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimProductCategory` (
  `ProductCategoryKey` int NOT NULL,
  `ProductCategoryName` text NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`ProductCategoryKey`)
DISTRIBUTED BY HASH(`ProductCategoryKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimProductSubcategory` (
  `ProductSubcategoryKey` int NOT NULL,
  `ProductSubcategoryName` text NOT NULL,
  `ProductCategoryKey` int NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`ProductSubcategoryKey`)
DISTRIBUTED BY HASH(`ProductSubcategoryKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimPromotion` (
  `PromotionKey` int NOT NULL,
  `PromotionName` text NOT NULL,
  `DiscountPercent` double NULL,
  `PromotionType` text NULL,
  `PromotionCategory` text NULL
) ENGINE=OLAP
DUPLICATE KEY(`PromotionKey`)
DISTRIBUTED BY HASH(`PromotionKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimSalesTerritory` (
  `SalesTerritoryKey` int NOT NULL,
  `GeographyKey` int NOT NULL,
  `SalesTerritoryName` text NOT NULL,
  `SalesTerritoryRegion` text NULL,
  `SalesTerritoryCountry` text NULL,
  `SalesTerritoryGroup` text NULL,
  `SalesTerritoryLevel` text NULL,
  `SalesTerritoryManager` text NULL,
  `Status` text NULL,
  `EmployeeKey` double NULL
) ENGINE=OLAP
DUPLICATE KEY(`SalesTerritoryKey`)
DISTRIBUTED BY HASH(`SalesTerritoryKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimScenario` (
  `ScenarioKey` int NOT NULL,
  `ScenarioName` text NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`ScenarioKey`)
DISTRIBUTED BY HASH(`ScenarioKey`) BUCKETS 1;

CREATE TABLE internal.retail.`DimStore` (
  `StoreKey` int NOT NULL,
  `GeographyKey` int NOT NULL,
  `StoreManager` text NULL,
  `StoreType` text NULL,
  `StoreName` text NOT NULL,
  `Status` text NULL,
  `OpenDate` text NULL,
  `CloseDate` text NULL,
  `EntityKey` double NULL,
  `StorePhone` text NULL,
  `StoreFax` text NULL,
  `CloseReason` text NULL,
  `EmployeeCount` double NULL,
  `SellingAreaSize` double NULL,
  `LastRemodelDate` text NULL,
  `EmployeeKey` double NULL
) ENGINE=OLAP
DUPLICATE KEY(`StoreKey`)
DISTRIBUTED BY HASH(`StoreKey`) BUCKETS 1;

CREATE TABLE internal.retail.`FactExchangeRate` (
  `ExchangeRateKey` int NOT NULL,
  `CurrencyKey` int NOT NULL,
  `DateKey` date NOT NULL,
  `AverageRate` double NOT NULL,
  `EndOfDayRate` double NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`ExchangeRateKey`)
DISTRIBUTED BY HASH(`ExchangeRateKey`) BUCKETS 1;

CREATE TABLE internal.retail.`FactITMachine` (
  `ITMachinekey` int NOT NULL,
  `MachineKey` int NOT NULL,
  `DateKey` date NOT NULL,
  `CostAmount` double NOT NULL,
  `CostType` text NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`ITMachinekey`)
DISTRIBUTED BY HASH(`ITMachinekey`) BUCKETS 1;

CREATE TABLE internal.retail.`FactITSLA` (
  `ITSLAkey` int NOT NULL,
  `DateKey` date NOT NULL,
  `StoreKey` int NOT NULL,
  `MachineKey` int NOT NULL,
  `OutageKey` int NOT NULL,
  `OutageStartTime` text NULL,
  `OutageEndTime` text NULL,
  `DownTime` double NULL
) ENGINE=OLAP
DUPLICATE KEY(`ITSLAkey`)
DISTRIBUTED BY HASH(`ITSLAkey`) BUCKETS 1;

CREATE TABLE internal.retail.`FactInventory` (
  `InventoryKey` int NOT NULL,
  `DateKey` date NOT NULL,
  `StoreKey` int NOT NULL,
  `ProductKey` int NOT NULL,
  `CurrencyKey` int NOT NULL,
  `OnHandQuantity` int NOT NULL,
  `OnOrderQuantity` int NOT NULL,
  `SafetyStockQuantity` int NOT NULL,
  `UnitCost` double NOT NULL,
  `DaysInStock` double NULL,
  `MinDayInStock` double NULL,
  `MaxDayInStock` double NULL,
  `Aging` double NULL
) ENGINE=OLAP
DUPLICATE KEY(`InventoryKey`)
DISTRIBUTED BY HASH(`InventoryKey`) BUCKETS 1;

CREATE TABLE internal.retail.`FactOnlineSales` (
  `OnlineSalesKey` bigint NOT NULL,
  `DateKey` date NOT NULL,
  `StoreKey` int NOT NULL,
  `ProductKey` int NOT NULL,
  `PromotionKey` int NOT NULL,
  `CurrencyKey` int NOT NULL,
  `CustomerKey` int NOT NULL,
  `SalesOrderNumber` text NOT NULL,
  `SalesOrderLineNumber` int NOT NULL,
  `SalesQuantity` int NOT NULL,
  `SalesAmount` double NOT NULL,
  `ReturnQuantity` int NOT NULL,
  `ReturnAmount` double NOT NULL,
  `DiscountQuantity` int NOT NULL,
  `DiscountAmount` double NOT NULL,
  `TotalCost` double NOT NULL,
  `UnitCost` double NOT NULL,
  `UnitPrice` double NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`OnlineSalesKey`)
DISTRIBUTED BY HASH(`OnlineSalesKey`) BUCKETS 1;

CREATE TABLE internal.retail.`FactSales` (
  `SalesKey` bigint NOT NULL,
  `DateKey` date NOT NULL,
  `channelKey` int NOT NULL,
  `StoreKey` int NOT NULL,
  `ProductKey` int NOT NULL,
  `PromotionKey` int NOT NULL,
  `CurrencyKey` int NOT NULL,
  `UnitCost` double NOT NULL,
  `UnitPrice` double NOT NULL,
  `SalesQuantity` int NOT NULL,
  `ReturnQuantity` int NOT NULL,
  `ReturnAmount` double NOT NULL,
  `DiscountQuantity` int NOT NULL,
  `DiscountAmount` double NOT NULL,
  `TotalCost` double NOT NULL,
  `SalesAmount` double NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`SalesKey`)
DISTRIBUTED BY HASH(`SalesKey`) BUCKETS 1;

CREATE TABLE internal.retail.`FactSalesQuota` (
  `SalesQuotaKey` int NOT NULL,
  `ChannelKey` int NOT NULL,
  `StoreKey` int NOT NULL,
  `ProductKey` int NOT NULL,
  `DateKey` date NOT NULL,
  `CurrencyKey` int NOT NULL,
  `ScenarioKey` int NOT NULL,
  `SalesQuantityQuota` double NULL,
  `SalesAmountQuota` double NULL,
  `GrossMarginQuota` double NULL
) ENGINE=OLAP
DUPLICATE KEY(`SalesQuotaKey`)
DISTRIBUTED BY HASH(`SalesQuotaKey`) BUCKETS 1;

CREATE TABLE internal.retail.`FactStrategyPlan` (
  `StrategyPlanKey` int NOT NULL,
  `DateKey` date NOT NULL,
  `EntityKey` int NOT NULL,
  `ScenarioKey` int NOT NULL,
  `AccountKey` int NOT NULL,
  `CurrencyKey` int NOT NULL,
  `ProductCategoryKey` int NOT NULL,
  `Amount` double NOT NULL
) ENGINE=OLAP
DUPLICATE KEY(`StrategyPlanKey`)
DISTRIBUTED BY HASH(`StrategyPlanKey`) BUCKETS 1;
